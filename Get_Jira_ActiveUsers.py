import requests
from requests.auth import HTTPBasicAuth
import json
import os
from datetime import datetime

# ---- Jira məlumatlarını daxil et ----
JIRA_DOMAIN = "https://tvbet.atlassian.net"  # öz domenini yaz
EMAIL = "chingiz.fazliahmadov@tvbet.tv"      # Atlassian hesab emailin
API_TOKEN = ""

# ---- Endpoint ----
url = f"{JIRA_DOMAIN}/rest/api/3/users/search"

params = {
    "maxResults": 1000,
    "startAt": 0
}

active_users = []

while True:
    response = requests.get(
        url,
        params=params,
        auth=HTTPBasicAuth(EMAIL, API_TOKEN),
        headers={"Accept": "application/json"}
    )
    
    if response.status_code != 200:
        print("❌ Xəta baş verdi:", response.status_code, response.text)
        break

    users = response.json()
    if not users:
        break

    for user in users:
        if user.get("active", False) and user.get("accountType") == "atlassian":
            active_users.append({
                "accountId": user.get("accountId"),
                "displayName": user.get("displayName"),
                "emailAddress": user.get("emailAddress", "hidden"),
                "active": True
            })

    params["startAt"] += len(users)

# ---- Nəticəni JSON fayla yaz ----
output_file = "users.json"
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(active_users, f, indent=4, ensure_ascii=False)

print(f"✅ {len(active_users)} aktiv istifadəçi fayla yazıldı: {output_file}")

# ---- Log üçün tarix qeyd et ----
log_entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {len(active_users)} aktiv user yeniləndi\n"
with open("log.txt", "a", encoding="utf-8") as log:
    log.write(log_entry)
