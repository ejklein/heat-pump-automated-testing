
import requests
import json
from pathlib import Path
from urllib.parse import urlsplit

# Configuration
BASE_URL = "https://evaklein-xtech.jamacloud.com/rest/v1"
TEST_CYCLE_ID = 20708
DRY_RUN = False

# Simulated final result
FINAL_STATUS = "PASSED"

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
    "Content-Type": "application/json"
}

print("Jama authentication successful.")

# Validate final status
if FINAL_STATUS not in ("PASSED", "FAILED"):
    raise ValueError(f"Unsupported final status: {FINAL_STATUS}")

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
completed_count = 0
skipped_count = 0

# Process all test runs
for run in test_runs:

    run_id = run["id"]
    url = f"{BASE_URL}/testruns/{run_id}"

    # Retrieve current test run details
    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()
    fields = response.json()["data"]["fields"]

    current_status = fields["testRunStatus"]

    # Only complete test runs currently in progress
    if current_status != "INPROGRESS":

        print(
            f"Skipping Test Run {run_id}: "
            f"{current_status}"
        )

        skipped_count += 1
        continue

    print(f"\nCompleting Test Run {run_id}")
    print(f"Name: {fields['name']}")

    steps = fields["testRunSteps"]

    # Apply simulated final results
    for index, step in enumerate(steps):

        step["status"] = FINAL_STATUS

        print(f"Step {index + 1}: {FINAL_STATUS}")

    # Prepare update payload
    if steps:
        payload = {
            "fields": {
                "testRunSteps": steps
            }
        }
    else:
        payload = {
            "fields": {
                "testRunStatus": FINAL_STATUS
            }
        }

    # Preview or publish results
    if DRY_RUN:
        print("DRY RUN - no data modified.")
        print(json.dumps(payload, indent=2))
        continue

    update_response = requests.put(
        url,
        headers=headers,
        json=payload,
        timeout=30
    )

    print(f"Update status: {update_response.status_code}")
    print(f"Update response: {update_response.text}")

    update_response.raise_for_status()

    # Verify final status
    verification = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    verification.raise_for_status()
    updated_fields = verification.json()["data"]["fields"]

    if updated_fields["testRunStatus"] != FINAL_STATUS:
        raise RuntimeError(
            f"Status verification failed for {run_id}. "
            f"Expected {FINAL_STATUS}, received "
            f"{updated_fields['testRunStatus']}"
        )

    completed_count += 1

    print(f"Test Run {run_id} completed successfully.")
    print(f"Overall status: {updated_fields['testRunStatus']}")

# Print summary
print("\n----------------------------------------")
print("Simulated test execution completed.")
print(f"Test Cycle: {TEST_CYCLE_ID}")
print(f"Test Runs found: {len(test_runs)}")
print(f"Test Runs completed: {completed_count}")
print(f"Test Runs skipped: {skipped_count}")
print("----------------------------------------")
