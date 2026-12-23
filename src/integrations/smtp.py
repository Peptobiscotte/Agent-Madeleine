from email.message import EmailMessage
import smtplib
import ssl


def send_email(
    message: EmailMessage,
    *,
    host: str,
    port: int,
    username: str,
    password: str,
) -> None:
    """Send a message through authenticated SMTP with mandatory STARTTLS.

    Return None when the SMTP server accepts all recipients. This does not
    confirm delivery or that the supplier has read the message. Connection,
    TLS, authentication and sending errors propagate to the caller. No retry
    is performed, to avoid accidentally sending an order twice.
    """
    context = ssl.create_default_context()

    with smtplib.SMTP(host=host, port=port, timeout=30) as server:
        server.ehlo()
        server.starttls(context=context)
        server.ehlo()
        server.login(username, password)

        refused_recipients = server.send_message(message)
        if refused_recipients:
            raise smtplib.SMTPRecipientsRefused(refused_recipients)
