import json
import unittest
from pathlib import Path

BASE_DIR = Path(__file__).parent

# Load exported Jama test runs
with (BASE_DIR / "test_runs.json").open(encoding="utf-8") as file:
    test_runs = json.load(file)

# Load automation mapping
with (BASE_DIR / "test_mapping.json").open(encoding="utf-8") as file:
    mapping = json.load(file)

execution_results = []

# Process all exported test runs
for run in test_runs:
    run_id = run["id"]
    fields = run["fields"]
    case_id = str(fields["testCase"])

    print(f"\nProcessing Test Run {run_id}")
    print(fields["name"])

    if case_id not in mapping:
        print("No automated implementation available. Skipping.")
        continue

    config = mapping[case_id]
    step_results = []

    for step_index, method in config["steps"].items():

        test_path = (
            f"{config['module']}."
            f"{config['class']}."
            f"{method}"
        )

        suite = unittest.defaultTestLoader.loadTestsFromName(
            test_path
        )

        result = unittest.TextTestRunner(
            verbosity=2
        ).run(suite)

        if result.testsRun != 1 or result.errors:
            raise RuntimeError(f"Execution error: {test_path}")

        if result.skipped:
            status = "NOT_RUN"
        else:
            status = "PASSED" if result.wasSuccessful() else "FAILED"

        step_results.append({
            "step_index": int(step_index),
            "test_method": method,
            "status": status
        })

    execution_results.append({
        "test_run_id": run_id,
        "test_case_id": int(case_id),
        "steps": step_results
    })

# Export execution results
output_file = BASE_DIR / "execution_results.json"

with output_file.open("w", encoding="utf-8") as file:
    json.dump(execution_results, file, indent=2)

print("\nExecution completed.")
print(f"Results saved to: {output_file}")
