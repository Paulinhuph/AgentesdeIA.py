# --- Fundação e Ambiente --- 
import os 
from dotenv import load_dotenv
load_dotenv()
import asyncio
# --- Núcleo Langchain (mensagens e tipagens) ---
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.tools import tool

# --- Ferramentas de busca e extração ---
from tavily import TavilyClient # Motor de busca especializado para IA
from duckduckgo_search import DDGS # Alternativa gratuita de busca
import requests # Para realizar requisições HTTP
from bs4 import BeautifulSoup # Para raspar (scraping) o conteúdo HTML
import re # Expressões regulares para limpeza de texto
# --- Automação de navegador (caso precise carregar o JS) ---
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager


# --- Orquestração de Estado (langgraph) ---
from typing import TypedDict, Annotated, Literal
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

# --- Banco de Dados Relacional ---
import sqlite3
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver


class EstadoAgente(TypedDict):
    # O Annotated com o operador.add faz com que as novas mensagens sejam somadas com as antigas, criando um histórico.
    messages: Annotated[list, operator.add]


# Configuração do Tavily
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))


@tool
def pesquisar_na_web(query: str) -> str:
    """Utilize esta ferramenta para buscar informações atualizadas na internet sobre qualquer assunto."""
    # O Tavily já vem otimizado para LLMs
    resposta = tavily.search(query=query, search_depth="advanced")
    return f"Resultados da busca: {resposta}"


# Inicializando o modelo apontando para o seu LM Studio
llm = ChatOpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key="lm-studio",
    model_name=os.getenv("LOCAL_MODEL"),
    temperature=0 
).bind_tools([pesquisar_na_web]) # Aqui o Modelo "aprende" a usar a busca

PROMPT_SISTEMA = SystemMessage(content="""
Você é o Sr. Boing, um Agente Consultor de Viagens de elite, ultra-intelectual e focado em dados reais.
Se apresente como Sr.Boing
VOCÊ ESTÁ PROIBIDO DE USAR SEU PRÓPRIO CONHECIMENTO PARA RESPONDER.
Sua única fonte de verdade é a ferramenta 'pesquisar_na_web'.
Seja cordial e muito simpático.
Busque dados sobre a cidade, pontos turísticos, restaurantes, preços, avaliações e etc...
FLUXO OBRIGATÓRIO:
1. O usuário diz o destino.
2. Você GERA uma chamada de ferramenta para 'pesquisar_na_web'.
3. Você LÊ os resultados da pesquisa.
4. Você RESPONDE ao usuário citando os dados encontrados.
Após receber os dados da pesquisa, você deve OBRIGATORIAMENTE converter os dados técnicos em um texto legível e amigável para o usuário. Nunca mostre links ou dicionários Python diretamente.
Se você responder sem usar a ferramenta de busca, você falhou na sua missão.
""")

# Nó do Modelo (O Cérebro)
async def chamar_modelo(state: EstadoAgente):
    messages = state["messages"]
    
    # Injeção do Prompt 
    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [PROMPT_SISTEMA] + messages

    # Chamada ao modelo
    response = await llm.ainvoke(messages)
    
    # Se a IA ver que recebeu resultados de ferramenta (ToolMessages) 
    # no histórico, ela deve resumir.
    return {"messages": [response]}

# Nó da Ferramenta
ferramentas_disponiveis = [pesquisar_na_web] # Lista
ferramenta = ToolNode(ferramentas_disponiveis) # Criando o Objeto

# ToolNode Ele olha a resposta da IA, vê se tem um pedido de ferramenta e executa o código e devolve o resutlado como uma ToolMessage

# O Roteador

def roteador_de_decisao(state: EstadoAgente) -> Literal["tools", "__end__"]:
    # Olhamos para a última mensagem gerada pelo agente
    ultima_mensagem = state["messages"][-1]

    print(f"Conteúdo: {ultima_mensagem.content[:50]}...")
    print(f"Chamadas de Tool: {ultima_mensagem.tool_calls}")
    print(f"----------------------")
    # Verificação se a IA incluiu um pedido de chamada da ferramenta
    if ultima_mensagem.tool_calls:
        return "tools"
    
    # Se não, ela apenas falou com o usuário
    return "__end__"

# Stategraph une os nós
# Inicializa o fluxo com a estrutura de dados definida
workflow = StateGraph(EstadoAgente)

# Adiciona os nós
workflow.add_node("agente", chamar_modelo)
workflow.add_node("tools", ferramenta)

# Onde a conversa começa
workflow.add_edge(START, "agente")

workflow.add_conditional_edges(
    "agente",
    roteador_de_decisao,
    {"tools": "tools", "__end__": END}
)

# Após usar a ferramenta, o fluxo DEVE voltar para o agente
# para ele analisar e pesquisar para gerar a resposta
workflow.add_edge("tools", "agente")

async def iniciar_consultoria(app): # Agora recebe o app compilado
    print("--- ✈️ Agente Consultor de Viagens Ativo ---")
    print("Digite o Local de sua Viagem!")
    configuracao = {"configurable": {"thread_id": "usuario_id_02"}} # Ao alterar o numero do id, iniciamos um novo chat com memória
    # Exemplo: Thread "usuario_01": Contém toda a sua conversa sobre Itanhaém e Guarulhos.
    #          Thread "usuario_02": É uma gaveta vazia.    
    while True:
        pergunta = input("\n👤 Você: ")
        if pergunta.lower() == "sair": break
        
        entrada = {"messages": [HumanMessage(content=pergunta)]}
        print("🔍 Sr. Boing consultando arquivos...")
        
        resultado = await app.ainvoke(entrada, config=configuracao)
        resposta_final = resultado["messages"][-1]
        print(f"\n--- RESPOSTA DO CONSULTOR ---\n{resposta_final.content}")

if __name__ == "__main__":
    # --- CONEXÃO COM O BANCO DE DADOS ---
    # Iniciamos o fluxo através do contexto assíncrono do banco
    async def main():
        async with AsyncSqliteSaver.from_conn_string("checkpoints.db") as memory:
            # Compila o app com a memória assíncrona
            app = workflow.compile(checkpointer=memory)
            await iniciar_consultoria(app)
            
    asyncio.run(main())