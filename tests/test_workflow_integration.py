
import json
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

WORKFLOW_FILE = (
    PROJECT_ROOT / "orchestration" / "integrated_workflow.py"
)

# Correct filename from integrated_workflow.py
OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "integrated_reclaim_report.json"
)


def test_integrated_workflow_file_exists():
    assert WORKFLOW_FILE.exists(), (
        f"Workflow file not found: {WORKFLOW_FILE}"
    )


def test_required_input_reports_exist():
    required_reports = [
        "customer_journey_report.json",
        "cart_abandonment_investigation.json",
        "return_prediction_investigation.json",
        "review_intelligence_investigation.json",
        "root_cause_investigation.json",
        "intervention_strategy.json",
    ]

    processed_dir = PROJECT_ROOT / "data" / "processed"

    missing_reports = [
        name for name in required_reports
        if not (processed_dir / name).exists()
    ]

    assert not missing_reports, (
        f"Missing input reports: {missing_reports}"
    )


def test_integrated_workflow_runs_successfully():
    result = subprocess.run(
        [sys.executable, "-m", "orchestration.integrated_workflow"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=180,
    )

    assert result.returncode == 0, (
        f"Workflow failed.\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )


def test_integrated_workflow_report_is_created():
    assert OUTPUT_FILE.exists(), (
        f"Output report not created: {OUTPUT_FILE}"
    )


def test_integrated_workflow_report_is_valid():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    assert isinstance(report, (dict, list))
    assert len(report) > 0


def test_integrated_workflow_report_has_content():
    with open(OUTPUT_FILE, "r", encoding="utf-8") as file:
        report = json.load(file)

    if isinstance(report, dict):
        assert len(report.keys()) > 0
    else:
        assert len(report) > 0
