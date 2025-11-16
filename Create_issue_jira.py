import requests
import json
from requests.auth import HTTPBasicAuth
import os

# ==== Jira məlumatları ====
jira_url = "https://tvbet.atlassian.net/rest/api/latest/issue"   
username = "chingiz.fazliahmadov@tvbet.tv"
api_token = ""

# ==== Fayl yolları ====
users_file = "users.json"            # get_users.py tərəfindən yaradılan
created_file = "created_users.json"  # artıq issue yaradılmış userlər

# ==== Mövcud yaradılmış userləri yüklə ====
if os.path.exists(created_file):
    with open(created_file, "r", encoding="utf-8") as f:
        created_users = json.load(f)
else:
    created_users = []

# ==== Yeni userləri oxu ====
with open(users_file, "r", encoding="utf-8") as f:
    users = json.load(f)

# ==== Hər user üçün issue yarat ====
for user in users:
    account_id = user["accountId"]
    display_name = user["displayName"]

    # Əgər artıq issue yaradılıbsa, keç
    if account_id in [u["accountId"] for u in created_users]:
        continue

    # JSON body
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

    # POST sorğu
    response = requests.post(
        jira_url,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        auth=HTTPBasicAuth(username, api_token)
    )

    if response.status_code == 201:
        print(f"✅ Issue yaradıldı: {display_name} ({response.json()['key']})")
        created_users.append({"accountId": account_id})
    else:
        print(f"❌ Xəta {display_name} üçün:", response.status_code, response.text)

# ==== Yaradılmış userləri saxla ====
with open(created_file, "w", encoding="utf-8") as f:
    json.dump(created_users, f, indent=4, ensure_ascii=False)

print(f"\n✅ Bütün yeni userlər üçün issue yaradıldı. Toplam issue: {len(created_users)}")
