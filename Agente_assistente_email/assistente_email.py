import os
import json
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv


load_dotenv()

# --- 1. CONFIGURAÇÃO DO GMAIL ---
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    
def get_gmail_service():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Carrega as credenciais que você acabou de subir!
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

# --- 2. CONFIGURAÇÃO DO MODELO LOCAL (LM STUDIO) ---
llm_local = ChatOpenAI(
    base_url=os.getenv("BASE_URL"), 
    api_key="lm-studio",
    model_name=os.getenv("LOCAL_MODEL"),
    temperature=0
)

async def processar_emails():
    service = get_gmail_service()
    results = service.users().messages().list(userId='me', maxResults=5).execute()
    messages = results.get('messages', [])

    print(f"\n--- 🤖 BILBO - ANALISANDO E AGINDO ---\n")

    for msg in messages:
        m = service.users().messages().get(userId='me', id=msg['id']).execute()
        snippet = m['snippet']
        subject = next((h['value'] for h in m['payload']['headers'] if h['name'] == 'Subject'), 'Sem Assunto')

        prompt = f"""
            ### CONTEXTO
            Você é o Bilbo, um assistente de triagem de e-mails para o Paulo, estudante de ADS.
            ### TAREFA
            Analise o e-mail abaixo e gere um resumo executivo de UMA ÚNICA LINHA.
            Assunto: {subject} | Conteúdo: {snippet}
            ### REGRAS
            1. Formato: [CATEGORIA] - Resumo direto.
            2. Categorias: [ESTÁGIO/VAGA], [MARKETING], [ESTUDOS], [SEGURANÇA], [OUTROS].
            RESUMO:
        """
                    
        response = await llm_local.ainvoke([HumanMessage(content=prompt)])
        
        # Simplificação Máxima: Apenas imprime o que a IA gerou
        print(f"📧 ASSUNTO ORIGINAL: {subject}")
        print(f"🤖 RESUMO DO BILBO: {response.content.strip()}")
        print("-" * 50)

if __name__ == "__main__":
    import asyncio
    asyncio.run(processar_emails())

    