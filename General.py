import requests
from requests.auth import HTTPBasicAuth
import json
import os
from datetime import datetime
import time

# ==== Jira məlumatları ====
JIRA_DOMAIN = "https://tvbet.atlassian.net"
EMAIL = "chingiz.fazliahmadov@tvbet.tv"
API_TOKEN = ""  # token yaz

GET_USERS_URL = f"{JIRA_DOMAIN}/rest/api/3/users/search"
CREATE_ISSUE_URL = f"{JIRA_DOMAIN}/rest/api/latest/issue"

USERS_FILE = "users.json"
CREATED_FILE = "created_users.json"


# -----------------------------------------------------------
# 1) Aktiv userləri Jira-dan çək və users.json yaz
# -----------------------------------------------------------
def fetch_active_users():
    params = {"maxResults": 1000, "startAt": 0}
    active_users = []

    while True:
        response = requests.get(
            GET_USERS_URL,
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
            email = user.get("emailAddress", "")
            account_id = user.get("accountId", "")

            # --- ✨ Əsas düzəliş: Email === AccountID olanları SKIP et ---
            if email == account_id:
                continue

            if (
                user.get("active", False)
                and user.get("accountType") == "atlassian"
            ):
                active_users.append({
                    "accountId": account_id,
                    "displayName": user.get("displayName"),
                    "emailAddress": email,
                    "active": True
                })

        params["startAt"] += len(users)

    # ---- JSON-a yaz ----
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(active_users, f, indent=4, ensure_ascii=False)

    print(f"📥 Aktiv userlər yeniləndi: {len(active_users)} nəfər")

    # Log
    with open("log.txt", "a", encoding="utf-8") as log:
        log.write(
            f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {len(active_users)} user fetched\n"
        )


# -----------------------------------------------------------
# 2) Yeni userlər üçün Staff Card yarat
# -----------------------------------------------------------
def create_staff_cards():
    # Yaradılmış userlər
    if os.path.exists(CREATED_FILE):
        with open(CREATED_FILE, "r", encoding="utf-8") as f:
            created_users = json.load(f)
    else:
        created_users = []

    created_ids = {u["accountId"] for u in created_users}

    # Yeni userlər
    with open(USERS_FILE, "r", encoding="utf-8") as f:
        users = json.load(f)

    for user in users:
        account_id = user["accountId"]
        display_name = user["displayName"]

        # Əgər artıq kart varsa keç
        if account_id in created_ids:
            continue

        payload = {
            "fields": {
                "project": {"key": "SD"},
                "issuetype": {"name": "Staff Card"},
                "summary": display_name,
                "customfield_12730": account_id,
                "customfield_12727": display_name,
                "customfield_12729": {"id": account_id}
            }
        }

        response = requests.post(
            CREATE_ISSUE_URL,
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            auth=HTTPBasicAuth(EMAIL, API_TOKEN)
        )

        if response.status_code == 201:
            issue_key = response.json()["key"]
            print(f"✅ Issue yaradıldı: {display_name} → {issue_key}")
            created_users.append({"accountId": account_id})
            created_ids.add(account_id)
        else:
            print(f"❌ Xəta {display_name} üçün:", response.status_code, response.text)

    # Yadda saxla
    with open(CREATED_FILE, "w", encoding="utf-8") as f:
        json.dump(created_users, f, indent=4, ensure_ascii=False)

    print(f"🏁 Toplam yaradılmış Staff Card sayı: {len(created_users)}")


# -----------------------------------------------------------
# 3) Loop – hər 5 saatdan bir run et
# -----------------------------------------------------------
def main_loop():
    while True:
        print("\n==============================")
        print("⏳ Proses başladı:", datetime.now())
        print("==============================")

        fetch_active_users()
        create_staff_cards()

        print("😴 5 saatlıq yuxu...")
        time.sleep(5 * 60 * 60)  # 5 saat


# Run
if __name__ == "__main__":
    main_loop()
