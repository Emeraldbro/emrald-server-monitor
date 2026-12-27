
import os
import json
import urllib.request
import urllib.parse

TOKEN = os.environ["BOT_TOKEN"]
CHANNEL = os.environ["CHANNEL_ID"]

STATE_FILE = "state.json"

SERVERS = {
    "Мій сервер": os.getenv("MY_SERVER_ADDRESS", "").strip(),
    "Сервер друга №1": os.getenv("FRIEND1_SERVER_ADDRESS", "").strip(),
    "Сервер друга №2": os.getenv("FRIEND2_SERVER_ADDRESS", "").strip()
}
}


def get_server_status(address):
    encoded = urllib.parse.quote(address, safe=":")
    url = (
        f"https://api.mcstatus.io/v2/status/java/"
        f"{encoded}?query=false&timeout=5"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "EmraldMonitor/1.0"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        data = json.loads(response.read().decode("utf-8"))

    if "online" not in data:
        raise RuntimeError("Invalid API response")

    return data["online"] is True


def send_message(message):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    payload = json.dumps({
        "chat_id": CHANNEL,
        "text": message
    }).encode("utf-8")

    request = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))

    if not result.get("ok"):
        raise RuntimeError("Telegram message failed")


def load_states():
    if not os.path.exists(STATE_FILE):
        return {}

    with open(STATE_FILE, "r") as file:
        data = json.load(file)

    # Migrate the old single-server state.
    if "online" in data:
        return {"Aternos": {"online": data["online"]}}

    return data.get("servers", {})


def main():
    previous_states = load_states()
    new_states = {}

    for name, address in SERVERS.items():

        if not address:
            print(f"Skipped {name}: address not configured")
            continue

        online = get_server_status(address)

        previous = previous_states.get(name, {}).get("online")

        print(f"{name}: {'ONLINE' if online else 'OFFLINE'}")

        if previous is None:
            print(f"Initial status for {name}: {online}")

            # Notify if a newly added server is already online.
            if online:
                send_message(
                    f"🟢 {name} ONLINE!\n\n"
                    f"IP: {address}\n"
                    "Заходьте грати! 🎮"
                )

        elif online != previous:

            if online:
                message = (
                    f"🟢 {name} ONLINE!\n\n"
                    f"IP: {address}\n"
                    "Заходьте грати! 🎮"
                )
            else:
                message = (
                    f"🔴 {name} OFFLINE!\n\n"
                    f"IP: {address}\n"
                    "Сервер більше недоступний."
                )

            send_message(message)
            print(f"Status changed for {name}: {online}")

        new_states[name] = {"online": online}

    with open(STATE_FILE, "w") as file:
        json.dump({"servers": new_states}, file, indent=2)


if __name__ == "__main__":
    main()
