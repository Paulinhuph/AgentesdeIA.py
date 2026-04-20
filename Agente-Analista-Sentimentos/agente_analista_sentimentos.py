import pandas as pd
from pysentimiento import create_analyzer # import do modelo
import os

# 1. Setup do Analisador (Modelo PT-BR)
print("🤖 Carregando cérebro de PLN (pysentimiento)...")
analisador = create_analyzer(task="sentiment", lang="pt")

# 2. Carregamento dos Dados
caminho_csv = r'C:\Dev\AgentesdeIA.py\Agente-Analista-Sentimentos\resenhas.csv'

dados = pd.read_csv(caminho_csv)
    
coluna_texto = 'Resenha' 

print(f"\n--- 📋 INICIANDO AVALIAÇÃO DE {len(dados)} RESENHAS ---\n")


# 3. Processamento e Exibição (LOOP)
for index, linha in dados.iterrows():
    texto_original = linha[coluna_texto]
    resultado = analisador.predict(texto_original)
    sentimento = resultado.output
    
    print(f"ID: {index} | Sentimento: [{sentimento}]")
    print(f"Trecho: {texto_original[:80]}...")
    print("-" * 50)

# 4. RESUMO FINAL (Mantenha fora do loop, sem espaços no início)
print("\n--- 📊 RESUMO FINAL DA OPERAÇÃO ---")
# Aqui fazemos a contagem uma única vez após processar tudo
dados['Sentimento'] = dados[coluna_texto].apply(lambda x: analisador.predict(x).output)
print(dados['Sentimento'].value_counts())