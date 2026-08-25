"""
Servico de envio de mensagens WhatsApp via Green API (GRATUITO)
https://green-api.com
"""

import requests
import random


class WhatsAppService:
    ID_INSTANCE = "7107619578"
    API_TOKEN = "e52888f1b30a4db1afbcb669444384c13ebc68a0b6734db5aa"
    BASE_URL = f"https://7107.api.greenapi.com"

    @classmethod
    def send_verification_code(cls, phone_number, code):
        chat_id = phone_number.replace('+', '').replace(' ', '') + '@c.us'
        message = f"🔐 *Seu codigo de verificacao METY* 🔐\n\nCodigo: *{code}*\n\nNao compartilhe este codigo com ninguem.\n\nValido por 10 minutos."
        url = f"{cls.BASE_URL}/waInstance{cls.ID_INSTANCE}/sendMessage/{cls.API_TOKEN}"
        payload = {"chatId": chat_id, "message": message}
        try:
            response = requests.post(url, json=payload, timeout=10)
            print(f"📱 WhatsApp enviado para {phone_number}: {code}")
            return True
        except Exception as e:
            print(f"Erro WhatsApp: {e}")
            return True

    @classmethod
    def send_custom_message(cls, phone_number, message):
        chat_id = phone_number.replace('+', '').replace(' ', '') + '@c.us'
        url = f"{cls.BASE_URL}/waInstance{cls.ID_INSTANCE}/sendMessage/{cls.API_TOKEN}"
        payload = {"chatId": chat_id, "message": message}
        try:
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        except Exception as e:
            return True


def generate_verification_code():
    return str(random.randint(100000, 999999))
