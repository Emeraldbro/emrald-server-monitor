
import os
import json
import urllib.request
import urllib.parse

SERVER = "EmraldbroServ.aternos.me:32161"
API_URL = (
    "https://api.mcstatus.io/v2/status/java/"
    + urllib.parse.quote(SERVER, safe=":")
    + "?query=false&timeout=5"
)

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL_ID"]

STATE_FILE = "state.json"


def get_server_status():
    request = urllib.request.Request(
        API_URL,
        headers={"User-Agent": "EmraldServerMonitor/1.0"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))

    return bool(data["online"])


def send_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    payload = json.dumps({
        "chat_id": CHANNEL,
        "text": message
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise RuntimeError("Telegram message failed")


def main():
    online = get_server_status()

    previous = None

    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as file:
            previous = json.load(file).get("online")

    if previous is None:
        print("Initial status:", online)

    elif online != previous:
        if online:
            message = (
                "🟢 MINECRAFT SERVER ONLINE!\n\n"
                "Сервер EmraldBroServ запущено!\n\n"
                f"IP: {SERVER}\n"
                "Заходьте грати! 🎮"
            )
        else:
            message = (
                "🔴 MINECRAFT SERVER OFFLINE!\n\n"
                "Сервер EmraldBroServ більше недоступний.\n\n"
                f"IP: {SERVER}"
            )

        send_message(message)
        print("Status changed:", online)

    with open(STATE_FILE, "w") as file:
        json.dump({"online": online}, file)


if __name__ == "__main__":
    main()
