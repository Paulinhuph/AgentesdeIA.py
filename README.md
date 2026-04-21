# 🤖 Ecossistema de Agentes de IA - Paulo Henrique 

Este repositório reúne uma série de agentes inteligentes desenvolvidos durante meus estudos em **Inteligência Artificial**. O foco principal é a aplicação prática de LLMs locais, orquestração de grafos de estado e integração com APIs de produtividade.

---

## 🚀 Tecnologias Utilizadas

* **Linguagem:** Python 3.13+
* **Orquestração:** LangChain & LangGraph
* **LLM Local:** LM Studio (Modelos compatíveis com OpenAI API)
* **APIs Externas:** Google Gmail API, Tavily Search
* **Banco de Dados:** MySQL (BI) & SQLite (Memória de Agentes)
* **Interface:** Terminal Interativo

---

## 📂 Estrutura do Projeto

### 1. 📧 Assistente de E-mail (Bilbo)
Agente especializado em varrer a caixa de entrada do Gmail, realizar a triagem categórica e gerar resumos executivos.
* **Destaque:** Implementação de fluxo OAuth2 e processamento de linguagem natural para classificação de prioridades.

### 2. 📊 Detetive de BI (Marketing)
Um agente capaz de transformar perguntas em linguagem natural em consultas SQL complexas.
* **Destaque:** Uso de `Tool Calling` para interagir com banco de dados MySQL e analisar métricas de vendas e clientes.

### 3. ✈️ Consultor de Viagens (Sr. Boing)
Agente de planejamento com persistência de memória (Checkpoints).
* **Destaque:** Uso de `AsyncSqliteSaver` para manter o contexto da conversa entre diferentes sessões.

### 4. 📦 Gestão de Estoque (TechStore)
Agente focado em lógica de inventário e suporte a decisões de reposição de produtos.

### 5. 👨🏻‍🏫 GeoAl Mentor
Chatbot com memória de sessão para orientar profissionais de Geociências (Geologia e Geofísica) na transição para Ciência de Dados e Inteligência Artificial.

### 6. 😊 Analista de Sentimentos
Agente especializado na análise de sentimentos em avaliações e comentários de clientes.
* **Destaque:** Processamento de datasets CSV com técnicas de NLP para classificação emocional.
https://huggingface.co/spaces/Paulinhuph/Agente_Analista_Sentimento

---

## 🛠️ Como Executar
### Pré-requisitos
1. Ter o **LM Studio** rodando localmente (padrão: `http://127.0.0.1:1234`).
2. Possuir um arquivo `credentials.json` na pasta do assistente de e-mail (obtido no Google Cloud Console).

### Instalação
1. Clone o repositório:
   ```bash
   git clone https://github.com/Paulinhuph/AgentesdeIA.git
