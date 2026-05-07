# Agente de Atendimento - Amor Sem Trigo

Este é o código base (MVP) do **Agente de Atendimento (Fase 1)** integrado ao WhatsApp (Meta Cloud API) e utilizando o **Google Gemini** para responder aos clientes.

## Estrutura do Projeto
- `main.py`: O servidor web que recebe e envia as mensagens (construído com FastAPI).
- `requirements.txt`: As dependências do Python necessárias para rodar o projeto.
- `.env.example`: Um modelo das chaves de API que você precisa configurar.

## 🚀 Como Rodar o Projeto

### 1. Instalar o Python
Para rodar este código, você precisa ter a linguagem Python instalada.
* Acesse o site oficial: https://www.python.org/downloads/
* Baixe e instale a versão mais recente para Windows. **IMPORTANTE:** Durante a instalação, marque a caixa que diz **"Add Python to PATH"**.

### 2. Configurar o Ambiente
Abra um terminal (PowerShell ou Prompt de Comando) e navegue até esta pasta:
```bash
cd "c:\Users\renat\OneDrive\Desktop\Native AI\AmorSemTrigo_Agents"
```

Instale as dependências executando:
```bash
pip install -r requirements.txt
```

### 3. Configurar as Chaves de API
1. Crie uma cópia do arquivo `.env.example` e renomeie para `.env`.
2. Preencha o arquivo `.env` com suas credenciais:
   * **WHATSAPP_TOKEN / PHONE_NUMBER_ID:** Você consegue isso criando um aplicativo no [Painel de Desenvolvedores da Meta](https://developers.facebook.com/).
   * **GEMINI_API_KEY:** Você consegue isso gerando uma chave no [Google AI Studio](https://aistudio.google.com/).

### 4. Iniciar o Servidor
Com tudo configurado, inicie o servidor:
```bash
python main.py
```

O servidor estará rodando em `http://localhost:8000`.

### 5. Expor o Servidor para a Internet (Para testar o Webhook da Meta)
A Meta precisa de uma URL pública (HTTPS) para enviar as mensagens do WhatsApp para o seu computador. 
Para testes locais, você pode usar uma ferramenta gratuita chamada **ngrok**.
1. Baixe o ngrok: https://ngrok.com/
2. No terminal, rode: `ngrok http 8000`
3. O ngrok vai gerar um link (ex: `https://abcd-1234.ngrok-free.app`). Pegue esse link e adicione `/webhook` no final. 
4. Coloque essa URL final no painel da Meta como a URL de Callback do Webhook. Use o mesmo `VERIFY_TOKEN` definido no seu arquivo `.env`.
