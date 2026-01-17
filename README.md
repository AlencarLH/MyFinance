# MyFinance - Dashboard Financeiro 

**MyFinance** é um projeto de Engenharia de Dados focado em automatizar o controle de finanças pessoais (pode ser adaptado para pequenas empresas). A pipeline ingere transações bancárias direto do e-mail, padroniza tudo, usa LLM (Gemini 2.0 Flash) para categorizar as transações e apresenta os resultados em um dashboard interativo criado com Streamlit.

<img src="assets/dashboard_demo.gif" width="800px" alt="Dashboard Preview"> 

## Arquitetura

O fluxo segue um pipeline ETL "semi-automatizado", rodando em Docker.
A injestão e processamento dos dados é automatizada, mas de início, eles precisam ser encaminhados manualmente para o G-mail (CSV).

<img src="assets/fluxograma.png" width="800px" alt="Dashboard Preview"> 

## Desafios Técnicos

Alguns pontos interessantes sobre as decisões tomadas durante o desenvolvimento e que definiram a arquitetura do projeto:

### 1. Fuga das APIs pagas (Open Banking)
A ideia original era conectar direto com APIs bancárias tipo Pluggy ou Belvo. O problema é que quase todas são pagas ou só aceitam empresas (B2B).

*   Em vez de pagar, o sistema usa a API do Gmail (Após os dados serem exportados a partir do app do banco). O script varre a caixa de entrada procurando faturas e extratos, baixa os CSVs e processa tudo.

### 2. Lidando com limites da IA (Gemini)
Usar LLM pra classificar linha por linha não escala. Fazer uma chamada de API pra cada gasto de padaria ou farmácia estoura o rate limit muito rápido e deixa o processo lento...

*   Partindo dessa premissa, foi implementada uma lógica de "batch processing". O sistema junta várias transações e manda tudo num único prompt pro Gemini. Isso derrubou muito o tempo e o custo de processamento.

### 3. Privacidade dos dados
Como esse projeto tornou-se público, não daria pra expor dados sensíveis no dashboard. (E como são categorizados com LLm, não é uma boa alimentar a IA da Google com dados tão pessoais...)

*   Pensando nisso, foi criada uma camada de sanitização rodando em tempo real. Antes de categorizar e plotar o gráfico, o código limpa nomes, CPFs e contas das descrições do PIX. O que aparece é só "Transferência Recebida", sem expor ninguém.

---

## O que o projeto faz?

*   Usuário exporta os extratos do app do banco para o Gmail.
*   Conecta no Gmail via OAuth 2.0 e puxa os extratos sozinho.
*   O Gemini vai categorizar o contexto. "UBER" entra em Transporte, "IFOOD" entra em Alimentação.
*   Dashboard interativo com gráficos e filtros, contendo:

    *   Análise Histórica pra ver se os gastos/income estão subindo ou descendo.
    *   Filtros por mês, crédito/débito ou categoria.
    *   Seleção pela legenda, destaca só uma categoria específica nos gráficos.

---

## Privacidade e Modo Demo (Dados Fictícios)

Para garantir a privacidade (e segurança), este repositório vem configurado por padrão com um banco de dados demonstrativo (`finance_data_mock.db`). Ele contém transações geradas aleatoriamente (salários, Uber, mercado...) para ilustrar o funcionamento do dashboard.

### E se eu quiser testar o projeto?

#### 1. Modo Demo (Padrão)
Se você apenas clonar e rodar, verá os dados fictícios.
*   Isso permite testar a ferramenta sem configurar chaves de API ou baixar e-mails reais.

#### 2. Modo Real (Uso Pessoal)
Para usar com SEUS dados:

1.  Configure as credenciais do Gmail em `credentials/` (vai precisar criar na API do Gmail).

2.  Crie um arquivo `.env` na raiz com sua chave do Gemini:
    ```env
    GEMINI_API_KEY="chave_gerada"
    ```
3.  Execute o script de limpeza para começar do zero:
    ```bash
    python scripts/use_real_db.py
    ```
4.  Rode o arquivo principal para iniciar o pipeline (`python my_finance.py`).

### Scripts Utilitários (`/scripts`)
Facilitam a troca entre "Demo" e "Realidade":

*   `generate_mock_db.py`: Gera novos dados falsos.
*   `use_mock_db.py`: Ativa o banco de dados falso (usado para tornar o projeto público).
*   `use_real_db.py`: Restaura o DB com dados reais (deleta o falso).

---

## Como Rodar (Docker)

O jeito mais fácil é usando Docker, assim não precisa instalar Python nem configurar ambiente na mão..

### Tenha instalado:
*   [Docker](https://www.docker.com/products/docker-desktop/)

### Passo a Passo:

1.  **Clone o repo**:
    ```bash
    git clone https://github.com/seu-usuario/MyFinance.git
    ```

2.  **Rode o container**:
    ```bash
    docker-compose up --build
    ```

3.  **Acesse**:
    Acesse o localhost no browser

---

## --> Stack

*   **Core**: Python
*   **Coleta**: Gmail API
*   **LLm**: Google Gemini Flash (para categorização)
*   **Banco**: SQLite
*   **Front**: Streamlit
*   **Infra**: Docker & Docker Compose

---

