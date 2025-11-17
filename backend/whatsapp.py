import requests
from typing import Dict, Optional
from backend.config import config

class WhatsAppManager:
    def __init__(self):
        self.token = config.whatsapp_token
        self.phone_id = config.whatsapp_phone_id
        self.is_configured = config.is_whatsapp_configured
        
        if self.is_configured:
            self.api_url = f"https://graph.facebook.com/v18.0/{self.phone_id}/messages"
            self.headers = {
                'Authorization': f'Bearer {self.token}',
                'Content-Type': 'application/json'
            }
        else:
            self.api_url = None
            self.headers = {}
    
    def send_message(self, to: str, message: str) -> Dict:
        if not self.is_configured or not self.api_url:
            print("⚠️  WhatsApp credentials not configured")
            return {
                "status": "error",
                "message": "WhatsApp não configurado. Configure WHATSAPP_TOKEN e WHATSAPP_PHONE_ID no arquivo .env"
            }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {
                "body": message
            }
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message_id": response.json().get('messages', [{}])[0].get('id')
                }
            else:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "details": response.text
                }
        except Exception as e:
            print(f"Erro ao enviar mensagem WhatsApp: {e}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def send_template_message(self, to: str, template_name: str, 
                            language_code: str = "pt_BR") -> Dict:
        if not self.is_configured or not self.api_url:
            return {
                "status": "error",
                "message": "WhatsApp não configurado"
            }
        
        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code
                }
            }
        }
        
        try:
            response = requests.post(
                self.api_url,
                headers=self.headers,
                json=payload,
                timeout=10
            )
            
            if response.status_code == 200:
                return {
                    "status": "success",
                    "message_id": response.json().get('messages', [{}])[0].get('id')
                }
            else:
                return {
                    "status": "error",
                    "code": response.status_code,
                    "details": response.text
                }
        except Exception as e:
            return {
                "status": "error",
                "message": str(e)
            }
    
    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        verify_token = config.whatsapp_verify_token
        
        if mode == "subscribe" and token == verify_token:
            return challenge
        return None
    
    def format_prediction_message(self, prediction: Dict) -> str:
        if "error" in prediction:
            return f"❌ {prediction['error']}"
        
        message = f"⚽ *PREVISÃO DE PARTIDA*\n\n"
        message += f"🏆 {prediction['match']}\n\n"
        message += f"📊 *Resultado Previsto:* {prediction['prediction']}\n\n"
        message += f"📈 *Probabilidades:*\n"
        
        for outcome, prob in prediction['probabilities'].items():
            message += f"  • {outcome}: {prob}\n"
        
        message += f"\n⚽ *Placar Estimado:* {prediction['estimated_score']}\n\n"
        message += f"📋 *Forma Recente:*\n"
        
        for team, form in prediction['team_forms'].items():
            message += f"  • {team}: {form}\n"
        
        message += f"\n📅 Confrontos diretos: {prediction['h2h_matches']} jogos\n"
        message += f"🕐 Análise: {prediction['analysis_date']}\n"
        
        return message

def send_message(to: str, message: str) -> Dict:
    manager = WhatsAppManager()
    return manager.send_message(to, message)
