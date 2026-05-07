import os
import json
import logging
from fastapi import FastAPI, Request, Response, HTTPException
import httpx
from google import genai
from dotenv import load_dotenv

# Carrega as variáveis do arquivo .env
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Amor Sem Trigo - Agente WhatsApp")

# Environment Variables
WHATSAPP_TOKEN = os.getenv("WHATSAPP_TOKEN", "seu_whatsapp_token_aqui")
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN", "seu_verify_token_aqui")
PHONE_NUMBER_ID = os.getenv("PHONE_NUMBER_ID", "seu_phone_number_id")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "sua_chave_gemini_aqui")

# Initialize Gemini Client
client = genai.Client(api_key=GEMINI_API_KEY)

# Carrega o System Prompt do arquivo externo
try:
    with open("system_prompt.txt", "r", encoding="utf-8") as f:
        SYSTEM_PROMPT = f.read()
except FileNotFoundError:
    SYSTEM_PROMPT = "Você é o Atendimento Virtual da Amor Sem Trigo."

async def send_whatsapp_message(to: str, message: str):
    """Envia uma mensagem de volta para o usuário via WhatsApp Cloud API."""
    url = f"https://graph.facebook.com/v25.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": message}
    }
    
    async with httpx.AsyncClient() as http_client:
        response = await http_client.post(url, headers=headers, json=data)
        if response.status_code != 200:
            logger.error(f"Erro ao enviar mensagem: {response.text}")

# Store active chats
active_chats = {}

async def process_message_with_gemini(phone_number: str, profile_name: str, user_message: str) -> str:
    """Envia a mensagem do usuário para o Gemini mantendo o histórico da conversa."""
    try:
        # Se for a primeira vez que o usuário manda mensagem, cria uma sessão de chat
        if phone_number not in active_chats:
            # Personaliza o prompt do sistema para incluir o nome do cliente
            custom_prompt = SYSTEM_PROMPT + f"\n\n[INFORMAÇÃO DO SISTEMA]: O nome do cliente com quem você está falando agora no WhatsApp é '{profile_name}'. Sempre que possível, seja caloroso e chame-o pelo nome."
            
            active_chats[phone_number] = client.chats.create(
                model='gemini-2.5-flash',
                config=genai.types.GenerateContentConfig(
                    system_instruction=custom_prompt,
                    temperature=0.7,
                )
            )
        
        # Envia a mensagem para a sessão específica do usuário
        chat = active_chats[phone_number]
        response = chat.send_message(user_message)
        return response.text
    except Exception as e:
        logger.error(f"Erro no Gemini: {e}")
        return "Desculpe, estou com uma instabilidade no momento. Pode tentar novamente em instantes?"

@app.get("/webhook")
async def verify_webhook(request: Request):
    """Endpoint para verificação do Webhook pela Meta."""
    mode = request.query_params.get("hub.mode")
    token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode and token:
        if mode == "subscribe" and token == VERIFY_TOKEN:
            logger.info("Webhook verificado com sucesso!")
            return Response(content=challenge, status_code=200)
        else:
            raise HTTPException(status_code=403, detail="Tokens de verificação não coincidem.")
    raise HTTPException(status_code=400, detail="Parâmetros ausentes.")

@app.post("/webhook")
async def receive_webhook(request: Request):
    """Endpoint para receber mensagens do WhatsApp."""
    try:
        body = await request.json()
        
        # Verifica se é uma mensagem do WhatsApp
        if body.get("object") == "whatsapp_business_account":
            for entry in body.get("entry", []):
                for change in entry.get("changes", []):
                    value = change.get("value", {})
                    messages = value.get("messages", [])
                    
                    if messages:
                        message = messages[0]
                        phone_number = message.get("from")
                        
                        # Extrai o nome do perfil do WhatsApp
                        contacts = value.get("contacts", [])
                        profile_name = "Cliente"
                        if contacts:
                            profile_name = contacts[0].get("profile", {}).get("name", "Cliente")
                        
                        if message.get("type") == "text":
                            text = message.get("text", {}).get("body")
                            logger.info(f"Mensagem recebida de {phone_number} ({profile_name}): {text}")
                            
                            # Processa com IA
                            ai_response = await process_message_with_gemini(phone_number, profile_name, text)
                            
                            # Envia resposta
                            await send_whatsapp_message(phone_number, ai_response)
                            
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"Erro ao processar webhook: {e}")
        return Response(status_code=500)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
