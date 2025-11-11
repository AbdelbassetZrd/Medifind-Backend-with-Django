from django.core.mail import send_mail
from .models import OTP

def send_otp_to_user(user):
    """Créer et envoyer un code OTP par email"""
    code = OTP.generate_otp()
    OTP.objects.create(user=user, code=code)

    subject = "Vérifiez votre compte MedFind"
    message = f"Bonjour {user.first_name},\n\nVotre code de vérification est : {code}\nCe code expirera dans 5 minutes."
    send_mail(subject, message, 'no-reply@medfind.com', [user.email])

