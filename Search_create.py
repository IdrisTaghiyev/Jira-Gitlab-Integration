import requests
import json
from requests.auth import HTTPBasicAuth
from urllib.parse import quote

# ==== Jira məlumatları ====
JIRA_DOMAIN = "https://tvbet.atlassian.net"
EMAIL = "chingiz.fazliahmadov@tvbet.tv"
API_TOKEN = ""

# ==== Fayl yolu ====
users_file = "users.json"  # get_users.py tərəfindən yaradılan JSON

# ==== Jira REST API v3 endpoint ====
jira_issue_url = f"{JIRA_DOMAIN}/rest/api/3/issue"
jira_search_url = f"{JIRA_DOMAIN}/rest/api/3/search/jql"

# ==== Aktiv userləri oxu ====
with open(users_file, "r", encoding="utf-8") as f:
    users = json.load(f)

# ==== Mövcud issue-ları çək ====
jql = 'project = SD AND issuetype = "Staff Card"'
payload = {
    "jql": jql,
    "fields": ["customfield_12727"],
    "maxResults": 1000
}

response = requests.post(
    jira_search_url,
    headers={"Accept": "application/json", "Content-Type": "application/json"},
    auth=HTTPBasicAuth(EMAIL, API_TOKEN),
    data=json.dumps(payload)
)

if response.status_code != 200:
    print("❌ Jira issue-ları çəkərkən xəta:", response.status_code, response.text)
    exit(1)

issues_data = response.json().get("issues", [])

# Mövcud issue-ların Full Name siyahısı
existing_fullnames = set()
for issue in issues_data:
    fullname = issue.get("fields", {}).get("customfield_12727", "")
    if fullname:
        existing_fullnames.add(fullname)

# ==== Yeni user üçün issue yarat ====
created_count = 0
for user in users:
    account_id = user["accountId"]
    display_name = user["displayName"]

    # Əgər artıq mövcuddursa → keç
    if display_name in existing_fullnames:
        print(f"⏭️ {display_name} artıq mövcuddur, keçildi.")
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

    resp = requests.post(
        jira_issue_url,
        headers={"Content-Type": "application/json"},
        data=json.dumps(payload),
        auth=HTTPBasicAuth(EMAIL, API_TOKEN)
    )

    if resp.status_code == 201:
        issue_key = resp.json().get("key")
        print(f"✅ Issue yaradıldı: {display_name} ({issue_key})")
        created_count += 1
    else:
        print(f"❌ Xəta {display_name} üçün:", resp.status_code, resp.text)

print(f"\n🎯 Yeni yaradılmış issue sayı: {created_count}")
