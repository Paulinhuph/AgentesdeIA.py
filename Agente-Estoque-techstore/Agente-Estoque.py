from openai import OpenAI  
import os # Operating System) ponte de comando, permite que o python interaja com arquivos, pastas e variáveis do computador
import re # identificar, extrair ou substituir padrões de texto de forma extremamente precisa. É o "tradutor" que permite ao Python entender o que a IA quer fazer.
import PyPDF2 # Leitor de PDF em python
from dotenv import load_dotenv


# 1. Ambiente: carrega as variáveis de configuração do arquivo oculto .env
load_dotenv()

# --- CONFIGURAÇÃO DO MOTOR (LM STUDIO) ---
# Define o endereço do servidor local do lm studio e a chave (necessária para a biblioteca OpenAI)
cliente = OpenAI(base_url=os.getenv("BASE_URL"), api_key="lm-studio")
# Identifica o nome do modelo carregado no seu LM Studio
MODELO_LOCAL = os.getenv("LOCAL_MODEL")

# Ferramentas Usadas:
def ferramenta_busca_estoque(termo_busca: str) -> str:
    """Busca informações no PDF de estoque."""
    texto_filtrado = []
    # Converte a busca em minúsculas e divide em palavras para facilitar o filtro
    palavras_chave = termo_busca.lower().split()

    try:
        # Abre o PDF em modo de leitura binária [cite: 1]
        with open("Agente-estoque-techstore/estoque-techstore.pdf", "rb") as arquivo:
            # Percorre todas as páginas do documento [cite: 23, 43]
            leitor = PyPDF2.PdfReader(arquivo)
            for pagina in leitor.pages:
                # Divide o texto da página em linhas individuais
                linhas = pagina.extract_text().split('\n')
                for i in range(len(linhas)):
                    # Se achar a palavra, pega a linha e a próxima (detalhes de preço/estoque)
                    if any(palavra in linhas[i].lower() for palavra in palavras_chave):
                        texto_filtrado.append(linhas[i])
                        if i + 1 < len(linhas): 
                            texto_filtrado.append(linhas[i+1])
        # Remove duplicatas e junta tudo em uma string única
        resultado = "\n".join(list(dict.fromkeys(texto_filtrado)))
        return resultado if resultado else "Nada encontrado no PDF."
    except Exception as e:
        return f"Erro ao ler PDF: {e}"

def ferramenta_calculadora(expressao: str) -> str:
    """Executa cálculos matemáticos simples."""
    try:
        # Limpa a expressão para segurança básica
        resultado = eval(expressao.replace(',', '.'))
        return f"{resultado:.2f}"
    except:
        return "Erro no cálculo."

# --- PROMPT DE ESTUDO (REACT) ---
PROMPT_SISTEMA = """
Você é um assistente de estoque da TechStore.
Você não tem conhecimento prévio, você deve usar as ferramentas.

Ciclo de trabalho:
1. Pensamento: O que você precisa saber?
2. Ação: ferramenta: argumento (ex: consultar_estoque: teclado)
3. PAUSA

Após a PAUSA, o sistema enviará uma Observação.
Só responda ao usuário quando tiver o dado real com 'Resposta: [sua resposta]'.
""".strip()

# --- LÓGICA DO AGENTE ---
def executar_chat():
    print("\n=== TECHSTORE AGENT (MODO TERMINAL) ===")
    print("Digite 'sair' para encerrar.\n")
    # Inicializa o histórico de mensagens com a instrução do sistema
    mensagens = [{"role": "system", "content": PROMPT_SISTEMA}]
    
    while True:
        pergunta = input("Você: ")
        if pergunta.lower() == 'sair': break
        # Adiciona a pergunta do usuário ao contexto da conversa
        mensagens.append({"role": "user", "content": pergunta})
        
        # Loop de raciocínio (O Agente pode pensar e agir até 5 vezes por pergunta (max 5 turnos).
        for i in range(5):
            try:
                # Chama o modelo local
                completion = cliente.chat.completions.create(
                    model=MODELO_LOCAL,
                    temperature=0, # Temperatura controla a criatividade, 0 garante respostas mais precisas
                    messages=mensagens,
                    stop=["PAUSA", "Observação:"] # Força a IA a parar para o Python agir
                )
                
                resposta_ia = completion.choices[0].message.content
                print(f"\n> IA Pensou:\n{resposta_ia}")
                
                # Se a IA já deu a resposta final, sai do loop de turnos
                if "Resposta:" in resposta_ia:
                    mensagens.append({"role": "assistant", "content": resposta_ia})
                    break
                
                # Procura por uma Ação via Regex
                match = re.search(r"Ação:\s*(\w+):\s*(.*)", resposta_ia, re.IGNORECASE)
                if match:
                    acao, arg = match.group(1).strip(), match.group(2).strip()
                    # DISPATCHER: Direciona a 'vontade' da IA para a função Python correta
                    if acao == "consultar_estoque":
                        obs = ferramenta_busca_estoque(arg)
                    elif acao == "calcular_custo":
                        obs = ferramenta_calculadora(arg)
                    else:
                        obs = "Erro: Ferramenta desconhecida."
                    
                    print(f"[EXECUTANDO {acao} NO PDF...]")
                    
                    # Alimenta a IA com o dado real do PDF
                    obs_formatada = f"Observação: {obs}"
                    mensagens.append({"role": "assistant", "content": resposta_ia})
                    mensagens.append({"role": "user", "content": obs_formatada})
                else:
                    break
                    
            except Exception as e:
                print(f"Erro na conexão com LM Studio: {e}")
                break

if __name__ == "__main__":
    executar_chat()