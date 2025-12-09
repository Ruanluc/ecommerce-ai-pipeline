import pandas as pd
import openai
from dotenv import load_dotenv
import os
import time  
import json 

# SETUP INICIAL
# Carrega variáveis de ambiente do arquivo .env
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError("A chave da API da OpenAI não foi encontrada no arquivo .env.")

# Configura a chave da OpenAI
openai.api_key = openai_api_key

# Caminho do arquivo de dados
DATA_FILE = "data/products.csv"
OUTPUT_FILE = "data/products_enriched.csv"

# EXTRACT: Lendo os dados do catálogo 
def extract_data(file_path):
    """Lê o CSV de produtos e retorna um DataFrame."""
    try:
        df = pd.read_csv(file_path)
        print(f"Dados extraídos com sucesso. Total de {len(df)} produtos.")
        return df
    except FileNotFoundError:
        print(f"ERRO: Arquivo '{file_path}' não encontrado.")
        return pd.DataFrame()


# TRANSFORM: Geração de Conteúdo com IA 

def generate_description_with_ai(product_name, specs, keywords, audience):
    """
    Chama a API do OpenAI para gerar a descrição e um título alternativo.
    """
    prompt = f"""
    Você é um Copywriter de E-commerce. Sua tarefa é criar uma descrição de produto e um título alternativo atraente.

    Nome do Produto: {product_name}
    Especificações: {specs}
    Palavras-chave SEO: {keywords}
    Público-alvo: {audience}

    Regras:
    1. A descrição deve ter no máximo 4 frases.
    2. Enfatize o benefício para o público-alvo.
    3. O Título Alternativo deve ser mais criativo que o nome original.

    Formate a saída EXATAMENTE assim (sem texto adicional):
    DESCRIÇÃO: [Sua descrição aqui]
    TÍTULO_ALT: [Seu título alternativo aqui]
    """
    
    # Chamada simulada (substituir pela chamada real da API)
    # completion = openai.ChatCompletion.create(...)
    
    # Simulação para desenvolvimento inicial, remova após configurar a API:
    return {
        "description": f"Este é o novo {product_name}, feito para {audience}. Suporta {specs}.",
        "title_alt": f"{product_name} - Otimizado para {audience}"
    }


def transform_data(df):
    """Aplica a função de IA a cada linha do DataFrame."""
    if df.empty:
        return df
    
    print("\nIniciando transformação com OpenAI (Geração de Descrições)...")
    
    # Itera sobre cada produto
    for index, row in df.iterrows():
        print(f"Processando produto ID {row['product_id']}...")
        
        # Chama a função de IA
        results = generate_description_with_ai(
            row['name'], 
            row['specifications'], 
            row['keywords'], 
            row['target_audience']
        )
        
        # Carrega os resultados nas novas colunas
        df.at[index, 'description_pt'] = results['description']
        df.at[index, 'title_option_2'] = results['title_alt']
        
    return df


# LOAD: Salvando os dados enriquecidos
def load_data(df, file_path):
    """Salva o DataFrame transformado de volta em um novo CSV."""
    df.to_csv(file_path, index=False)
    print(f"\nDados enriquecidos salvos em '{file_path}'.")


# EXECUÇÃO PRINCIPAL DO PIPELINE
def run_pipeline():
    df_raw = extract_data(DATA_FILE)
    if not df_raw.empty:
        df_transformed = transform_data(df_raw)
        load_data(df_transformed, OUTPUT_FILE)


if __name__ == "__main__":
    run_pipeline()