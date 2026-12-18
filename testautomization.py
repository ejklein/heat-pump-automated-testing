import requests
import random


# Configuration
import json
import os
from pathlib import Path
from urllib.parse import urlsplit

auth_file = Path(os.environ["JAMA_AUTH_FILE"])
with auth_file.open(encoding="utf-8-sig") as file:
    credentials = json.load(file)
CLIENT_ID = credentials["client_id"]
CLIENT_SECRET = credentials["client_secret"]
BASE_URL = 'https://evaklein-xtech.jamacloud.com/rest/v1'
PROJECT_ID = 98  # project ID where you upload the results
ITEM_TYPE_ID = 213  # Automated Test Result
PARENT_ITEM_ID = 18008  # Valid parent item (e.g., a Set or Folder)
VERIFICATION_CASE_ID = 18013  # traceability will be created to this verification case (by ID)
RELATIONSHIP_TYPE_ID = 4  # the ID of the relationship type between your newly added items and the verification case
PICKLIST_FIELD_KEY = 'test_result$213'

# ECG test cases using Greek letters
ecg_cases = {
    "α": "Normal sinus rhythm",
    "β": "Sinus bradycardia",
    "γ": "Sinus tachycardia",
    "δ": "Atrial fibrillation",
    "ε": "Ventricular tachycardia",
    "ζ": "ST elevation",
    "η": "ST depression",
    "θ": "PVCs",
    "ι": "LBBB",
    "κ": "RBBB",
    "λ": "T-wave inversion",
    "μ": "QT prolongation"
}

origin = f"{urlsplit(BASE_URL).scheme}://{urlsplit(BASE_URL).netloc}"
token_url = origin + "/rest/oauth/token"
token_response = requests.post(
    token_url,
    auth=(CLIENT_ID, CLIENT_SECRET),
    data={"grant_type": "client_credentials"},
    timeout=30,
)
token_response.raise_for_status()
access_token = token_response.json()["access_token"]

for greek, condition in ecg_cases.items():
    print(f"\n📡 Creating test result for {greek} – {condition}")
    result_value = random.choice([942, 943])  # 942 = Passed, 943 = Failed

    payload = {
        "project": PROJECT_ID,
        "itemType": ITEM_TYPE_ID,
        "location": {
            "parent": {
                "item": PARENT_ITEM_ID
            }
        },
        "fields": {
            "name": f"ECG Test – {greek} ({condition})",
            "description": f"Automated test result for {condition}",
            PICKLIST_FIELD_KEY: result_value
        }
    }

    item_response = requests.post(
        f"{BASE_URL}/items",
        headers={"Authorization": f"Bearer {access_token}"},
        json=payload,
        timeout=30,
    )
    if item_response.status_code != 201:
        print("❌ Failed to create item.")
        print("Status Code:", item_response.status_code)
        print("Response Body:", item_response.text)
        continue

    new_item_id = item_response.json()['meta']['id']
    print(f"✅ Created item ID: {new_item_id}")

    # Create relationship (Verification Case → Test Result)
    relationship_payload = {
        "fromItem": VERIFICATION_CASE_ID,
        "toItem": new_item_id,
        "relationshipType": RELATIONSHIP_TYPE_ID
    }

rel_response = requests.post(
    f"{BASE_URL}/relationships",
    headers={"Authorization": f"Bearer {access_token}"},
    json=relationship_payload,
    timeout=30,
)
if rel_response.status_code != 201:
    print("❌ Failed to create relationship.")
    print("Status Code:", rel_response.status_code)
    print("Response Body:", rel_response.text)
    continue

print(f"🔗 Linked to verification case {VERIFICATION_CASE_ID}")