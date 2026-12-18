
import requests
import json
from pathlib import Path
from urllib.parse import urlsplit

# Configuration
BASE_URL = "https://evaklein-xtech.jamacloud.com/rest/v1"
BASE_DIR = Path(__file__).parent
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
access_token = token_response.json()["access_token"]

headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

print("Jama authentication successful.")

# Load execution results
with (BASE_DIR / "execution_results.json").open(
        encoding="utf-8"
) as file:
    execution_results = json.load(file)

if not execution_results:
    print("No test runs requiring execution.")

# Process all executed test runs
for execution in execution_results:

    run_id = execution["test_run_id"]
    url = f"{BASE_URL}/testruns/{run_id}"

    print(f"\nProcessing Test Run {run_id}")

    # Retrieve current test run
    response = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()
    fields = response.json()["data"]["fields"]

    # Protect test runs that are no longer NOT_RUN
    if fields["testRunStatus"] != "NOT_RUN":
        print(
            f"Skipping Test Run {run_id}: "
            f"Current status is {fields['testRunStatus']}"
        )
        continue

    # Validate test case mapping
    if fields["testCase"] != execution["test_case_id"]:
        raise ValueError(f"Test Case mismatch for {run_id}")

    steps = fields["testRunSteps"]

    # Validate step coverage
    indices = [
        result["step_index"]
        for result in execution["steps"]
    ]

    if sorted(indices) != list(range(len(steps))):
        raise ValueError(f"Incomplete step mapping for {run_id}")

    # Apply execution results
    statuses = {
        result["status"]
        for result in execution["steps"]
    }

    if statuses == {"INPROGRESS"}:

        # At least two steps are required for this simulation
        if len(steps) < 2:
            raise ValueError(
                f"Cannot simulate INPROGRESS for Test Run "
                f"{run_id} with fewer than two steps."
            )

        # Simulate partial test execution
        steps[0]["status"] = "PASSED"

        for step in steps[1:]:
            step["status"] = "NOT_RUN"

        payload = {
            "fields": {
                "testRunSteps": steps
            }
        }

        print("Simulating partial test execution.")

        for index, step in enumerate(steps):
            print(f"Step {index + 1}: {step['status']}")

    else:
        for result in execution["steps"]:

            index = result["step_index"]
            status = result["status"]

            if status not in ("PASSED", "FAILED"):
                raise ValueError(f"Unsupported status: {status}")

            steps[index]["status"] = status

            print(f"Step {index + 1}: {status}")

        payload = {
            "fields": {
                "testRunSteps": steps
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

    # Verify updated test run
    verification = requests.get(
        url,
        headers=headers,
        timeout=30
    )

    verification.raise_for_status()
    updated_fields = verification.json()["data"]["fields"]

    print(f"Overall status: {updated_fields['testRunStatus']}")

    if statuses == {"INPROGRESS"}:
        if updated_fields["testRunStatus"] != "INPROGRESS":
            raise RuntimeError(
                f"Status verification failed for {run_id}. "
                f"Expected INPROGRESS, received "
                f"{updated_fields['testRunStatus']}"
            )
    else:
        for result in execution["steps"]:
            index = result["step_index"]

            if updated_fields["testRunSteps"][index]["status"] != result["status"]:
                raise RuntimeError(
                    f"Update verification failed for {run_id}"
                )

    print(f"Test Run {run_id} updated successfully.")

print("\nPublishing completed.")
