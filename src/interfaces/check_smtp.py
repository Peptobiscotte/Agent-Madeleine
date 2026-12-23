import os
from email.message import EmailMessage

from dotenv import load_dotenv

from ..integrations.smtp import send_email


def main() -> None:
    """Send a standalone SMTP test to the configured test recipient."""
    load_dotenv()

    host = os.environ["SMTP_HOST"]
    port = int(os.environ["SMTP_PORT"])
    username = os.environ["SMTP_USERNAME"]
    password = os.environ["SMTP_PASSWORD"]
    sender = os.environ["SMTP_FROM"]
    recipient = os.environ["SMTP_TEST_RECIPIENT"]
    if not all((host, username, password, sender, recipient)):
        raise ValueError("La configuration SMTP de test est incomplète.")

    message = EmailMessage()
    message["From"] = sender
    message["To"] = recipient
    message["Subject"] = "Test SMTP - Agent Madeleine"
    message.set_content(
        "Bonjour,\n\n"
        "Ceci est un test de connexion SMTP de l'Agent Madeleine.\n"
        "Ce message ne constitue pas une commande fournisseur.\n"
    )

    send_email(
        message,
        host=host,
        port=port,
        username=username,
        password=password,
    )
    print("Message de test accepté par le serveur SMTP.")
    print("Vérifie sa réception dans la boîte destinataire ou de test.")


if __name__ == "__main__":
    main()
