import requests
import json
from pathlib import Path
from urllib.parse import urlsplit

# Configuration
BASE_URL = "https://evaklein-xtech.jamacloud.com/rest/v1"
TEST_CYCLE_ID = 20708
BASE_DIR = Path(__file__).parent

# Load local credentials
auth_file = Path(
    r"C:\Users\EvaKlein\AppData\Local\github-copilot\intellij\mcp.auth-xtech.json"
)

with auth_file.open(encoding="utf-8-sig") as file:
    credentials = json.load(file)

# Authenticate
origin = f"{urlsplit(BASE_URL).scheme}://{urlsplit(BASE_URL).netloc}"

token_response = requests.post(
    origin + "/rest/oauth/token",
    auth=(
        credentials["client_id"],
        credentials["client_secret"]
    ),
    data={"grant_type": "client_credentials"},
    timeout=30
)

token_response.raise_for_status()

headers = {
    "Authorization": f"Bearer {token_response.json()['access_token']}"
}

print("Jama authentication successful.")

# Retrieve all test runs
url = f"{BASE_URL}/testcycles/{TEST_CYCLE_ID}/testruns"

test_runs = []
start_at = 0

while True:
    response = requests.get(
        url,
        headers=headers,
        params={
            "startAt": start_at,
            "maxResults": 50
        },
        timeout=30
    )

    response.raise_for_status()
    result = response.json()

    batch = result["data"]
    test_runs.extend(batch)

    start_at += len(batch)
    total = result["meta"]["pageInfo"]["totalResults"]

    if start_at >= total:
        break

    if not batch:
        raise RuntimeError("Incomplete test run export.")

# Retrieve complete test run details
complete_runs = []

for run in test_runs:
    response = requests.get(
        f"{BASE_URL}/testruns/{run['id']}",
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    details = response.json()["data"]
    complete_runs.append(details)

    fields = details["fields"]

    print(
        f"Run ID: {details['id']} | "
        f"Name: {fields['name']} | "
        f"Status: {fields['testRunStatus']} | "
        f"Steps: {len(fields['testRunSteps'])}"
    )

# Save export
output_file = BASE_DIR / "test_runs.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(
        complete_runs,
        file,
        indent=2,
        ensure_ascii=False
    )

print(f"\nExported Test Runs: {len(complete_runs)}")
print(f"Export saved to: {output_file}")