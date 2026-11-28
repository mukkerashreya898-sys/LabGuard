import os
import requests

API_URL = os.environ.get(
    "LABGUARD_API_URL",
    "http://127.0.0.1:5000"
)

SYSTEM_ID = os.environ.get("LABGUARD_SYSTEM_ID", "1")

AGENT_TOKEN = os.environ.get(
    "LABGUARD_AGENT_TOKEN",
    "change-this-labguard-agent-token"
)


def report_startup():
    url = f"{API_URL}/api/agent/startup/{SYSTEM_ID}"

    headers = {
        "X-LabGuard-Token": AGENT_TOKEN
    }

    try:
        response = requests.post(
            url,
            headers=headers,
            timeout=10
        )

        print("Status Code:", response.status_code)
        print("Response:", response.text)

    except requests.RequestException as error:
        print("Connection Error:", error)


if __name__ == "__main__":
    report_startup()