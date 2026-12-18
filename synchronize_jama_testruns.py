
import requests
import json
from pathlib import Path
from urllib.parse import urlsplit

# Configuration
BASE_URL = "https://evaklein-xtech.jamacloud.com/rest/v1"
TEST_CYCLE_ID = 20708
DRY_RUN = False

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
    "Authorization": f"Bearer {token_response.json()['access_token']}",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

print("Jama authentication successful.")

# Retrieve all test runs from the selected test cycle
test_runs = []
start_at = 0

while True:
    response = requests.get(
        f"{BASE_URL}/testcycles/{TEST_CYCLE_ID}/testruns",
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
        raise RuntimeError("Incomplete test run retrieval.")

print(f"Test Cycle: {TEST_CYCLE_ID}")
print(f"Test Runs found: {len(test_runs)}")

# Initialize counters
updated_count = 0
skipped_count = 0

# Synchronize test runs with latest test case versions
for run in test_runs:

    run_id = run["id"]

    print(f"\nChecking Test Run {run_id}")

    url = f"{BASE_URL}/testruns/{run_id}/updatedtestcase"

    if DRY_RUN:
        print(f"DRY RUN - POST {url}")
        continue

    response = requests.post(
        url,
        headers=headers,
        timeout=30
    )

    # Skip test runs that are already up to date
    if response.status_code == 400:

        message = response.json().get("meta", {}).get("message", "")

        if message == "Test run is already up to date.":
            print(f"Test Run {run_id} is already up to date. Skipping.")
            skipped_count += 1
            continue

    # Handle unexpected API errors
    print(f"Response status: {response.status_code}")
    print(f"Response: {response.text}")

    response.raise_for_status()

    # Count successfully synchronized test runs
    updated_count += 1

    print(f"Test Run {run_id} synchronization successful.")

# Print synchronization summary
print("\n----------------------------------------")
print("Synchronization completed.")
print(f"Test Cycle: {TEST_CYCLE_ID}")
print(f"Test Runs found: {len(test_runs)}")
print(f"Test Runs synchronized: {updated_count}")
print(f"Test Runs already up to date: {skipped_count}")
print("----------------------------------------")
