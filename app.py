from flask import Flask, request
import requests
import os

app = Flask(__name__)

# Variáveis de ambiente
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN")
ACCESS_TOKEN = os.environ.get("WHATSAPP_TOKEN")
PHONE_ID = os.environ.get("PHONE_ID")


@app.route("/", methods=["GET"])
def home():
    return "Bot do WhatsApp online!", 200


# Endpoint usado pela Meta para verificar o webhook
@app.route("/webhook", methods=["GET"])
def verify():
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if token == VERIFY_TOKEN:
        return challenge, 200

    return "Token inválido", 403


# Endpoint que recebe mensagens do WhatsApp
@app.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json(silent=True) or {}

    print("Webhook recebido:", data)

    for entry in data.get("entry", []):
        for change in entry.get("changes", []):
            value = change.get("value", {})

            messages = value.get("messages", [])

            for message in messages:
                remetente = message.get("from", "")

                # Verifica se é uma mensagem de texto
                if message.get("type") == "text":
                    texto = message.get("text", {}).get("body", "")

                    print(f"Mensagem recebida de {remetente}: {texto}")

                    enviar_resposta(
                        remetente,
                        "Recebemos sua mensagem!"
                    )

    return "OK", 200


def enviar_resposta(para, texto):
    url = f"https://graph.facebook.com/v19.0/{PHONE_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": para,
        "type": "text",
        "text": {
            "body": texto
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=20
    )

    print("Resposta da API:", response.status_code)
    print(response.text)

    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)