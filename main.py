import requests
import json
from requests.auth import HTTPBasicAuth

JIRA_URL = "https://tvbet.atlassian.net"
EMAIL = "chingiz.fazliahmadov@tvbet.tv"
API_TOKEN = ""

OUTPUT_FILE = "final_jira_users.json"

API_ENDPOINT = f"{JIRA_URL}/rest/api/3/users/search"

all_users = []
start_at = 0

while True:
    params = {
        "startAt": start_at,
        "maxResults": 100,
        "active": True,
        "accountType": "atlassian"   # <-- ƏN DÜZGÜN FILTER
    }

    response = requests.get(
        API_ENDPOINT,
        params=params,
        auth=HTTPBasicAuth(EMAIL, API_TOKEN)
    )

    if response.status_code != 200:
        print("Error:", response.status_code, response.text)
        break

    users = response.json()
    if not users:
        break

    all_users.extend(users)
    start_at += 100

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(all_users, f, indent=4, ensure_ascii=False)

print(f"✅ {len(all_users)} REAL Atlassian Directory istifadəçisi yazıldı")
