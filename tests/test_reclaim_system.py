
import json
import sys
from pathlib import Path

import pandas as pd
import pytest


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[1]

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


# ==========================================
# 2. TEST PROJECT DIRECTORIES
# ==========================================

def test_project_directories_exist():

    required_directories = [
        BASE_DIR / "agents",
        BASE_DIR / "ml",
        BASE_DIR / "data",
        BASE_DIR / "data" / "processed",
        BASE_DIR / "orchestration",
        BASE_DIR / "simulator",
        BASE_DIR / "tests",
    ]

    for directory in required_directories:
        assert directory.exists(), (
            f"Missing project directory: {directory}"
        )


# ==========================================
# 3. TEST IMPORTANT PROJECT FILES
# ==========================================

def test_important_files_exist():

    required_files = [
        BASE_DIR / "agents" / "customer_journey_agent.py",
        BASE_DIR / "agents" / "cart_abandonment_agent.py",
        BASE_DIR / "agents" / "return_prediction_agent.py",
        BASE_DIR / "agents" / "review_intelligence_agent.py",
        BASE_DIR / "agents" / "root_cause_investigator.py",
        BASE_DIR / "agents" / "intervention_strategy_agent.py",
        BASE_DIR / "orchestration" / "integrated_workflow.py",
        BASE_DIR / "orchestration" / "agent_trace_logger.py",
        BASE_DIR / "simulator" / "business_impact_simulator.py",
    ]

    for file_path in required_files:
        assert file_path.exists(), (
            f"Missing project file: {file_path}"
        )


# ==========================================
# 4. TEST JSON REPORT LOADING
# ==========================================

def test_json_reports_are_valid():

    report_directory = BASE_DIR / "data" / "processed"

    if not report_directory.exists():
        pytest.skip("Processed data directory not available.")

    report_files = list(
        report_directory.glob("*.json")
    )

    if not report_files:
        pytest.skip("No JSON reports generated yet.")

    for report_file in report_files:

        with open(
            report_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        assert isinstance(data, (dict, list)), (
            f"Unexpected JSON structure in {report_file.name}"
        )


# ==========================================
# 5. TEST CART MODEL
# ==========================================

def test_cart_model_exists():

    model_path = (
        BASE_DIR
        / "ml"
        / "models"
        / "cart_abandonment_model.joblib"
    )

    assert model_path.exists(), (
        "Cart abandonment model not found."
    )


# ==========================================
# 6. TEST RETURN MODEL
# ==========================================

def test_return_model_exists():

    model_path = (
        BASE_DIR
        / "ml"
        / "models"
        / "return_prediction_model.joblib"
    )

    assert model_path.exists(), (
        "Return prediction model not found."
    )


# ==========================================
# 7. TEST SYNTHETIC CART DATA
# ==========================================

def test_cart_dataset():

    dataset_path = (
        BASE_DIR
        / "data"
        / "synthetic"
        / "cart_abandonment_data.csv"
    )

    assert dataset_path.exists(), (
        "Synthetic cart dataset not found."
    )

    df = pd.read_csv(dataset_path)

    assert not df.empty

    required_columns = [
        "session_id",
        "cart_value",
        "shipping_cost",
        "cart_abandoned",
    ]

    for column in required_columns:
        assert column in df.columns, (
            f"Missing cart column: {column}"
        )


# ==========================================
# 8. TEST SIMULATED RETURN DATA
# ==========================================

def test_return_dataset():

    dataset_path = (
        BASE_DIR
        / "data"
        / "synthetic"
        / "return_prediction_data.csv"
    )

    assert dataset_path.exists(), (
        "Return prediction dataset not found."
    )

    df = pd.read_csv(dataset_path)

    assert not df.empty

    assert "returned_simulated" in df.columns, (
        "Simulated return target column missing."
    )


# ==========================================
# 9. TEST BUSINESS IMPACT REPORT
# ==========================================

def test_business_impact_report():

    report_path = (
        BASE_DIR
        / "data"
        / "processed"
        / "business_impact_report.json"
    )

    assert report_path.exists(), (
        "Business impact report not found."
    )

    with open(
        report_path,
        "r",
        encoding="utf-8"
    ) as file:

        report = json.load(file)

    assert "baseline" in report
    assert "scenarios" in report

    assert isinstance(report["scenarios"], list)


# ==========================================
# 10. TEST AGENT TRACE REPORT
# ==========================================

def test_agent_trace_report():

    report_path = (
        BASE_DIR
        / "data"
        / "processed"
        / "agent_execution_trace.json"
    )

    assert report_path.exists(), (
        "Agent execution trace report not found."
    )

    with open(
        report_path,
        "r",
        encoding="utf-8"
    ) as file:

        report = json.load(file)

    assert "traces" in report
    assert isinstance(report["traces"], list)


# ==========================================
# 11. TEST SIMULATED ACTION SAFETY
# ==========================================

def test_actions_are_not_real_store_execution():

    action_path = (
        BASE_DIR
        / "simulator"
        / "simulated_actions.json"
    )

    if not action_path.exists():
        pytest.skip("Simulated action file not found.")

    with open(
        action_path,
        "r",
        encoding="utf-8"
    ) as file:

        actions = json.load(file)

    content = json.dumps(actions).lower()

    # This project should not claim that its sandbox
    # records are actual live store executions.
    assert "real store execution" not in content


# ==========================================
# 12. TEST COMPLETION
# ==========================================

def test_project_name():

    project_name = "RECLAIM AI"

    assert project_name == "RECLAIM AI"
