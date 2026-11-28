
import urllib.request
import urllib.error
import os
from datetime import datetime

from config import Config

API_URL = "http://127.0.0.1:5000"
SYSTEM_ID = 1

LOG_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "shutdown_agent.log"
)


def write_log(message):
    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(
            datetime.now().isoformat() + " - " + message + "\n"
        )


def report_shutdown():
    url = f"{API_URL}/api/agent/shutdown/{SYSTEM_ID}"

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
        with urllib.request.urlopen(request, timeout=8) as response:
            result = response.read().decode("utf-8")
            write_log("SUCCESS: " + result)

    except urllib.error.HTTPError as error:
        write_log("HTTP ERROR: " + str(error))

    except Exception as error:
        write_log("CONNECTION ERROR: " + repr(error))


if __name__ == "__main__":
    report_shutdown()
