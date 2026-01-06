# 🛍️ Pipeline ETL: Gerador de Descrições de Produtos com IA

## 🎯 Objetivo do Projeto
Este projeto demonstra um pipeline de **ETL (Extract, Transform, Load)** automatizado em Python, utilizando a **Inteligência Artificial Generativa (OpenAI GPT-4)** para criar conteúdo de marketing otimizado para e-commerce.

O objetivo é resolver o desafio de escalabilidade na criação de descrições de produtos atraentes e ricas em SEO, transformando dados brutos de um catálogo em texto criativo de alto valor.

## ✨ Tecnologias Utilizadas
| Categoria | Ferramenta | Propósito |
| :--- | :--- | :--- |
| **Linguagem** | Python | Orquestração do Pipeline. |
| **Manipulação de Dados** | Pandas | Leitura (`.csv`) e manipulação do catálogo de produtos. |
| **IA Generativa** | OpenAI GPT-4 | Transformação de dados estruturados em copywriting criativo (descrições e títulos). |
| **Segurança** | python-dotenv | Gerenciamento seguro da chave API da OpenAI. |

## ⚙️ Arquitetura do Pipeline ETL

### 1. **Extract (Extração)**
O pipeline lê os dados brutos dos produtos (Nome, Especificações, Público-alvo) a partir do arquivo **`data/products.csv`**.

### 2. **Transform (Transformação com IA)**
Para cada produto, o script faz uma chamada robusta à API do OpenAI (GPT-4) com um **Prompt Estruturado** solicitando:
* Uma descrição de produto otimizada para o público-alvo (máximo 4 frases).
* Um título alternativo para testes A/B.
O modelo é instruído a retornar os resultados em **formato JSON** para garantir a integridade da extração dos dados.

### 3. **Load (Carregamento)**
Os dados originais são combinados com as novas descrições e títulos gerados pela IA, e o resultado final é salvo no novo arquivo **`data/products_enriched.csv`**.

## 🛠️ Como Executar o Projeto (Guia de Setup)

1.  **Clone o repositório:**
    ```bash
    git clone [SEU_LINK_DO_REPOSITORIO]
    ```

2.  **Crie e Ative o Ambiente Virtual:**
    ```bash
    python -m venv venv
    # Windows:
    .\venv\Scripts\activate
    # Linux/Mac:
    source venv/bin/activate
    ```

3.  **Instale as Dependências:**
    ```bash
    pip install -r requirements.txt 
    # ou manualmente:
    # pip install pandas openai python-dotenv
    ```

4.  **Configure a Chave API:**
    Crie um arquivo chamado **`.env`** na raiz do projeto com sua chave da OpenAI. (Não envie este arquivo para o GitHub!)
    ```
    OPENAI_API_KEY="SUA_CHAVE_AQUI"
    ```

5.  **Execute o Pipeline:**
    ```bash
    python main.py
    ```

## 🔧 Customização

Você pode alterar o **nome da financeira** exibido na interface definindo a variável de ambiente `COMPANY_NAME` (ou adicionar no arquivo `.env`). Exemplo:

```
COMPANY_NAME="Minha Financeira"
```

Ao iniciar o serviço (via Waitress/NSSM/Docker), a aplicação usará esse valor nos templates.

## 📊 Demonstração de Resultados

**Exemplo de Entrada (`data/products.csv`):**
```csv
product_id,name,specifications,keywords,target_audience
101,Cadeira Gamer Alpha,Design ergonômico, conforto, jogadores e streamers
```

## 🔧 Deploy & Healthcheck

- Endpoint útil: `GET /healthz` — retorna `200` com JSON `{ "status":"ok", "templates_exist": true, "template_files": [...] }` quando a aplicação e os templates estão disponíveis. Use este endpoint para monitoramento / probes.
- Ao rodar em Windows com NSSM, configure o comando para executar com Waitress: `python -m waitress --listen=0.0.0.0:5000 Ricardo:app` e direcione logs para um arquivo (já incluído no repositório em `logs/`).

