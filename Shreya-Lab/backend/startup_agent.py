import urllib.request
import urllib.error

from config import Config

API_URL = "http://192.168.2.136:5000"
SYSTEM_ID = 1


def report_startup():
    url = f"{API_URL}/api/agent/startup/{SYSTEM_ID}"

    request = urllib.request.Request(
        url,
        data=b"{}",
        headers={
            "X-LabGuard-Token": Config.AGENT_TOKEN,
            "Content-Type": "application/json"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            print(response.read().decode("utf-8"))

    except urllib.error.URLError as error:
        print("LabGuard server connection failed:", error)


if __name__ == "__main__":
    report_startup()