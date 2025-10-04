from twilio.rest import Client
from app.core.config import settings
import random

def send_verification_sms(to_phone_number: str, code: str):
    client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    message = client.messages.create(
        to=to_phone_number,
        from_=settings.TWILIO_PHONE_NUMBER,
        body=f"Tu código de verificación de Swapit es: {code}"
    )
    return message.sid

def generate_verification_code() -> str:
    return str(random.randint(100000, 999999))


