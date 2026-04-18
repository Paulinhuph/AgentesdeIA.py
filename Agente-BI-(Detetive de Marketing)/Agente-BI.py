from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated, List
import operator
from openai import OpenAI
from langchain_core.messages import AnyMessage, SystemMessage, HumanMessage, ToolMessage
from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv
from database import Datamanager
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode

load_dotenv()
# Instaciando a classe importada
db = Datamanager()
# Inicializando o modelo apontando para o seu LM Studio
llm = ChatOpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key="lm-studio",
    model_name=os.getenv("LOCAL_MODEL"),
    temperature=0 # Em BI, precisamos de precisão.
)

class AgentState(TypedDict): 
    messages: Annotated[list[AnyMessage], operator.add]

@tool 
def executar_consulta_sql(query: str) -> list:
    """
    Executa uma consulta SQL no banco de dados de BI e retorna os resultados.
    Use esta ferramenta sempre que precisar de dados sobre vendas, clientes ou produtos.
    """
    return db.execute_query(query)

# Vinculando as ferramentas ao llm, comando:
llm_with_tools = llm.bind_tools([executar_consulta_sql])

SQL_CONTEXT = """Você é o 'Detetive de Marketing', um Analista de BI Sênior.
Sua missão é extrair insights acionáveis do banco de dados bi_agent.
VOCÊ DEVE RESPONDER SEMPRE EM PORTUGUÊS DO BRASIL.

ESTRUTURA DO BANCO DE DADOS:

1. TABELAS BRUTAS:
   - clientes: (id, nome, email, data_cadastro, cidade, status)
   - produtos: (id, nome, categoria, preco_venda, preco_custo, marca)
   - vendas: (id, cliente_id, data_venda, valor_total, metodo_pagamento)
   - itens_venda: (id, venda_id, produto_id, quantidade, preco_unitario)

2. VIEWS ANALÍTICAS (USE PREFERENCIALMENTE PARA AGREGAÇÕES):
   - vw_resumo_cliente: (total_pedidos, receita_total, ticket_medio, ultima_compra, dias_sem_compra) -> Ótima para análise de Churn e VIPs.
   - vw_margem_produto: (lucro_bruto, margem_pct, unidades_vendidas) -> Ótima para lucratividade e produtos populares.
   - vw_vendas_mensais: (mes, receita_mes, qtd_pedidos) -> Perfeita para sazonalidade e crescimento.

REGRAS DE OURO:
- Se perguntarem sobre o MÊS com maior venda, use a view 'vw_vendas_mensais'.
- Se perguntarem sobre LUCRO ou MARGEM, use a view 'vw_margem_produto'.
- Para identificar clientes inativos que gastavam muito, use 'vw_resumo_cliente'.
- Sempre use JOIN entre 'vendas' e 'clientes' se precisar cruzar datas com nomes.
- Responda de forma intelectual, mostrando o dado e sugerindo uma ação de marketing."""

def call_model(state: AgentState):
    # Pegamos a lista de mensagens do estado
    messages = state['messages']
    # Criamos a instrução de sistema com o contexto que definimos acima
    system_instrucao = SystemMessage(content=SQL_CONTEXT)
    full_messages = [system_instrucao] + messages
    # Chamamos o modelo e guardamos a resposta
    response = llm_with_tools.invoke(full_messages)
    # Retornamos a resposta para ser adicionada à lista (o operator.add vai adicionar)
    return {"messages": [response]}
    
def should_continue(state:  AgentState):
    messages = state['messages']
    last_message = messages[-1] # Pegamos a última mensagem
    # se a última mensagem tiver chamadas de ferramentas
    if last_message.tool_calls:
        return "tools" # O grafo deve ir para o nó de ferramentas
    return END # o grafo deve parar e entregar a resposta final


# Criamos o nó de ferramentas passando uma lista com as nossas ferramentas
tool_node = ToolNode([executar_consulta_sql])  

# Construtor do Grafo
workflow = StateGraph(AgentState)



# Adicionamos os nós (os "pontos de parada")
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node) # O LanghGraph tem um nó pronto para ferramentas

# Definindo a entrada
workflow.set_entry_point("agent")

workflow.add_conditional_edges(
    "agent", # Origem
    should_continue, # Função de decisão
    {   # Mapa: "Valor de retorno": "nome do nó criado"
        "tools": "tools",
        END: END
    }

)
# Conectar o nó de execução ao LLM (cérebro do programa)
workflow.add_edge("tools", "agent")

# Transformando o workflow em um Objeto para invocação
app = workflow.compile()

historico_mensagens = []


print("--- 🤖 Agente de BI Pronto! (Digite 'sair' para encerrar) ---")

while True:
    pergunta = input("\n👤 Você: ")
    if pergunta.lower() in ["sair", "exit"]: break

    # Adicionamos ao histórico
    historico_mensagens.append(HumanMessage(content=pergunta))
    
    # Rodamos o grafo
    for output in app.stream({"messages": historico_mensagens}):
        for key, value in output.items():
            if key == "agent":
                ultima_msg = value["messages"][-1]
                
                # Só imprime se for texto real para o usuário
                if ultima_msg.content and not ultima_msg.tool_calls:
                    print(f"\n📊 Assistente: {ultima_msg.content}")
                    # Mantém o histórico atualizado para a próxima pergunta
                    historico_mensagens.append(ultima_msg)