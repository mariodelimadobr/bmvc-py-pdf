#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import smtplib
import ssl
import csv
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.utils import formatdate, make_msgid

# VARS CONFIG SERVER MAIL (recomenda-se usar variáveis de ambiente em produção)
DOMAIN_SITE = os.getenv("SMTP_DOMAIN", "example.com")
SMTP_HOST = os.getenv("SMTP_HOST", "mail.example.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "contact@example.com")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "EXAMPLE_PASS")
SMTP_FROM_EMAIL = os.getenv("SMTP_FROM_EMAIL", "contact@example.com")
SMTP_FROM_NAME = os.getenv("SMTP_FROM_NAME", "Python PDF Manager")

# DICIONÁRIO DE TRADUÇÕES (SUBJECT, BODY E LOGS)
TRANSLATIONS = {
    "en-US": {
        "subject": "Hello, {name}!",
        "body": "Hello {name},\n\nThis is a personalized message.\n\nBest regards,\n{from_name}\n{from_email}",
        "log_send_msg": "Message sent to",
        "log_send_all_message": "All emails sent successfully!",
    },
    "it-IT": {
        "subject": "Ciao, {name}!",
        "body": "Ciao {name},\n\nQuesto è un messaggio personalizzato.\n\nCordiali saluti,\n{from_name}\n{from_email}",
        "log_send_msg": "Messaggio inviato a",
        "log_send_all_message": "Tutte le email sono state inviate correttamente!",
    },
    "pt-BR": {
        "subject": "Olá, {name}!",
        "body": "Olá {name},\n\nEsta é uma mensagem personalizada.\n\nAtenciosamente,\n{from_name}\n{from_email}",
        "log_send_msg": "Mensagem enviada para",
        "log_send_all_message": "Todos os e-mails foram enviados com sucesso!",
    },
}

FILE_MAILING_CSV = Path(__file__).parent / "mailing.csv"


def main():
    print("=== Send Mail & Translate ===\n")

    if not FILE_MAILING_CSV.exists():
        print(f"[!] Arquivo não encontrado: {FILE_MAILING_CSV}")
        print(
            "    Copie 'mailing.csv.example' para 'mailing.csv' e configure os destinatários."
        )
        return

    print("Idiomas disponíveis: pt-BR, en-US, it-IT")
    mail_lang = input("Escolha o idioma (Enter = 'pt-BR'): ").strip() or "pt-BR"
    lang_data = TRANSLATIONS.get(mail_lang, TRANSLATIONS["en-US"])

    if mail_lang not in TRANSLATIONS:
        print(f"[AVISO] Idioma '{mail_lang}' não encontrado. Usando fallback 'en-US'.")
        mail_lang = "en-US"

    if SMTP_PASSWORD == "EXAMPLE_PASS" or SMTP_HOST == "mail.example.com":
        print(
            "\n[!] ATENÇÃO: Configure SMTP_HOST, SMTP_USERNAME e SMTP_PASSWORD\n"
            "    no arquivo ou via variáveis de ambiente antes de enviar e-mails reais."
        )
        return

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as server:
            server.login(SMTP_USERNAME, SMTP_PASSWORD)

            with open(FILE_MAILING_CSV, newline="", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                sent_count = 0

                for row in reader:
                    to_name = row.get("name", "").strip()
                    to_email = row.get("email", "").strip()

                    if not to_email:
                        continue

                    subject_content = lang_data["subject"].format(name=to_name)
                    body_content = lang_data["body"].format(
                        name=to_name,
                        from_name=SMTP_FROM_NAME,
                        from_email=SMTP_FROM_EMAIL,
                    )

                    msg = MIMEMultipart()
                    msg["From"] = f"{SMTP_FROM_NAME} <{SMTP_FROM_EMAIL}>"
                    msg["To"] = to_email
                    msg["Subject"] = subject_content
                    msg["Date"] = formatdate()
                    msg["Message-ID"] = make_msgid(domain=DOMAIN_SITE)

                    msg.attach(MIMEText(body_content, "plain", "utf-8"))

                    server.sendmail(SMTP_FROM_EMAIL, to_email, msg.as_string())
                    sent_count += 1
                    print(
                        f"  [OK] {lang_data['log_send_msg']} {to_name} ({to_email}) [{mail_lang}]"
                    )

        print(f"\n{lang_data['log_send_all_message']} ({sent_count} enviado(s))")

    except Exception as e:
        print(f"\n[ERRO] Falha ao enviar e-mails: {e}")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
