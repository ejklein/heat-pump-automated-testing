import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Demo configuration
START_STATUS = "INPROGRESS"

# Load all exported test runs
with (BASE_DIR / "test_runs.json").open(
        encoding="utf-8"
) as file:
    test_runs = json.load(file)

# Only process test runs requiring execution
test_runs = [
    run for run in test_runs
    if run["fields"]["testRunStatus"] == "NOT_RUN"
]

test_runs.sort(key=lambda run: run["id"])

execution_results = []

# Determine starting status
if START_STATUS == "AUTO":
    previous_status = (
        test_runs[0]["fields"]["testRunStatus"]
        if test_runs else "NOT_RUN"
    )

    start_status = (
        "FAILED" if previous_status == "PASSED"
        else "PASSED"
    )
else:
    start_status = START_STATUS

# Generate alternating simulated results
for index, run in enumerate(test_runs):

    fields = run["fields"]

    status = start_status

    step_results = []

    for step_index, step in enumerate(
            fields["testRunSteps"]
    ):
        step_results.append({
            "step_index": step_index,
            "test_method": "demo_simulation",
            "status": status
        })

    execution_results.append({
        "test_run_id": run["id"],
        "test_case_id": fields["testCase"],
        "steps": step_results
    })

    print(
        f"Test Run {run['id']} | "
        f"{fields['name']} | {status}"
    )

# Save simulated results
output_file = BASE_DIR / "execution_results.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(execution_results, file, indent=2)

print(f"\nSimulated Test Runs: {len(execution_results)}")
print("Demo simulation completed.")