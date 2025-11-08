# Casamento MVP (Protótipo Full-Stack)

Este é um protótipo de **Produto Mínimo Viável (MVP)** de uma plataforma web de sites de casamento, similar ao iCasei.com.br, desenvolvido com **Python (Flask)**, **SQLite**, **HTML5**, **CSS3** e **JavaScript**.

O objetivo é demonstrar as funcionalidades principais de forma auto-contida e testável localmente.

## Requisitos

*   Python 3.x
*   Pip (gerenciador de pacotes do Python)

## Instalação

1.  **Clone ou descarregue o projeto:**
    ```bash
    # Se estivesse num repositório
    # git clone <url-do-repo>
    # cd casamento_mvp
    ```
    *No ambiente atual, o projeto já está na pasta `casamento_mvp`.*

2.  **Instale as dependências do Python:**
    ```bash
    pip install Flask
    ```

3.  **Inicialize a Base de Dados:**
    O ficheiro `app.py` irá criar automaticamente a base de dados `casamento.db` e aplicar o `schema.sql` na primeira execução.

## Como Rodar Localmente

1.  **Navegue até a pasta do projeto:**
    ```bash
    cd casamento_mvp
    ```

2.  **Execute a aplicação Flask:**
    ```bash
    python app.py
    ```
    A aplicação será iniciada em `http://127.0.0.1:5000/` (ou `localhost:5000`).

## Como Testar as Funcionalidades

### 1. Autenticação e Criação de Site

*   **Aceda:** `http://localhost:5000/`
*   **Registo:** Clique em "Registar" e crie uma conta (ex: `user: teste`, `pass: 123`, `url: teste-site`).
*   **Login:** Faça login com as credenciais criadas.
*   **Dados de Exemplo:** Um casal fictício já está pré-carregado no DB:
    *   **Login:** `joaoemaria` / `123456`
    *   **URL do Site:** `http://localhost:5000/joao-e-maria`

### 2. Personalização do Site

*   **Aceda:** `http://localhost:5000/dashboard`
*   Clique em **"Personalizar Site"**.
*   Altere o título, a história e cole um código `<iframe>` do Google Maps e do YouTube (mock) nos campos correspondentes.
*   **Teste de Planos:** Tente selecionar o tema **"Premium (Black Only)"**. Se o utilizador logado não tiver o plano 'black', receberá uma mensagem de erro (Mock de restrição de recurso).

### 3. Gerenciamento de Convidados (RSVP)

*   **Aceda:** `http://localhost:5000/dashboard` e clique em **"Gerir RSVP"**.
*   **Adicionar Manualmente:** Use o formulário para adicionar um novo convidado (ex: `Nome: João da Silva`, `Acompanhantes: 3`).
*   **Confirmação Online (Convidado):**
    *   Aceda ao site do casal (ex: `http://localhost:5000/joao-e-maria`).
    *   Vá à secção **"Confirmação de Presença (RSVP)"**.
    *   Preencha o formulário (ex: `Seu Nome: Ana Silva`, `Nº de Pessoas: 2`, `Presença: Confirmado`).
    *   Verifique no dashboard que o status do convidado foi atualizado.

### 4. Lista de Presentes (Mock)

*   **Aceda:** `http://localhost:5000/joao-e-maria`
*   Vá à secção **"Lista de Presentes (Mock)"**.
*   Preencha o formulário de doação (ex: `Valor: 200.00`).
*   **Verificação:** Aceda ao dashboard e clique em **"Gerir Presentes"** para ver o presente registado, incluindo o cálculo da taxa regressiva (Mock).

### 5. Álbum Compartilhado e Mensagens

*   **Aceda:** `http://localhost:5000/joao-e-maria`
*   **Álbum:** Use o formulário **"Enviar Foto (Mock)"**. O upload é simulado, mas um registo é criado no DB.
*   **Mensagens:** Use o formulário **"Deixe uma Mensagem"** para enviar um recado que aparecerá na lista.

### 6. Planos de Assinatura (Mock)

*   **Aceda:** `http://localhost:5000/plans`
*   Clique em **"Fazer Upgrade (Mock)"** para simular a mudança de plano (o plano é atualizado na base de dados).

## Limitações do Protótipo (MVP)

Este é um MVP e, como tal, possui as seguintes limitações:

*   **Pagamentos Reais:** Não há integração com gateways de pagamento reais. A doação de presentes é um **mock** que apenas regista a transação no banco de dados.
*   **Upload de Ficheiros:** O upload de fotos no álbum compartilhado é um **mock**. O ficheiro não é realmente guardado no servidor, apenas o registo no DB é criado.
*   **AJAX Polling:** A atualização em tempo real de RSVP no dashboard é simulada no `script.js` (apenas um `console.log`), mas o mecanismo de atualização do DB está funcional.
*   **Segurança:** A autenticação é básica (sem *hashing* de passwords) e a segurança contra injeções SQL é garantida pelo uso de *prepared statements* do `sqlite3` no Python, mas não é um sistema de segurança de nível de produção.

## Passos para Deploy no GitHub

1.  **Crie um novo repositório** no GitHub (ex: `casamento-mvp`).
2.  **Inicialize o Git** na pasta do projeto:
    ```bash
    git init
    ```
3.  **Adicione os ficheiros** ao *staging area*:
    ```bash
    git add .
    ```
4.  **Faça o primeiro commit:**
    ```bash
    git commit -m "MVP inicial da plataforma de casamento"
    ```
5.  **Ligue o repositório local ao remoto** (substitua `[URL_DO_SEU_REPO]`):
    ```bash
    git remote add origin [URL_DO_SEU_REPO]
    ```
6.  **Envie o código** para o GitHub:
    ```bash
    git push -u origin master
    ```
