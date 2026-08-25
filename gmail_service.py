import os
import base64
import requests
from email.mime.text import MIMEText
from dotenv import load_dotenv

# Carregar variáveis do .env
load_dotenv()

def enviar_codigo_confirmacao(email_destino, codigo):
    try:
        token_url = "https://oauth2.googleapis.com/token"
        token_data = {
            "client_id": os.environ.get("GMAIL_CLIENT_ID"),
            "client_secret": os.environ.get("GMAIL_CLIENT_SECRET"),
            "refresh_token": os.environ.get("GMAIL_REFRESH_TOKEN"),
            "grant_type": "refresh_token"
        }
        
        token_response = requests.post(token_url, data=token_data)
        
        if token_response.status_code != 200:
            print(f"Erro ao obter token: {token_response.text}")
            return False
        
        access_token = token_response.json()["access_token"]
        
        msg = MIMEText(
            f"Seu código de verificação METY é: {codigo}\n\n"
            f"Este código expira em 10 minutos."
        )
        msg["To"] = email_destino
        msg["From"] = os.environ.get("GMAIL_FROM_EMAIL")
        msg["Subject"] = "Código de Verificação METY"
        
        raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
        
        gmail_url = "https://gmail.googleapis.com/gmail/v1/users/me/messages/send"
        headers = {
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json"
        }
        body = {"raw": raw}
        
        response = requests.post(gmail_url, headers=headers, json=body)
        
        if response.status_code == 200:
            return True
        else:
            print(f"Erro ao enviar: {response.text}")
            return False
            
    except Exception as e:
        print(f"Erro: {e}")
        return False
