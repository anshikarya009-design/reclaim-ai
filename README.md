
# RECLAIM AI
### Agentic AI-Powered E-Commerce Returns & Cart Abandonment Intelligence System

RECLAIM AI is an intelligent e-commerce analytics and decision-support platform designed to investigate cart abandonment, predict potential product returns, identify customer pain points, and recommend business interventions.

Instead of automatically offering discounts to recover abandoned carts, RECLAIM AI investigates the underlying reasons behind customer behaviour and suggests evidence-based improvements.

---

## Project Overview

E-commerce businesses face two major challenges:

- Customers abandon shopping carts before completing purchases.
- Customers return products because of delivery delays, product-quality concerns, or inaccurate product information.

These problems are often analysed separately.

RECLAIM AI connects customer journey analytics, cart abandonment investigation, return-risk prediction, review intelligence, and business impact simulation into one unified platform.

### Core Objective

Transform fragmented e-commerce data into actionable business insights through analytics, machine learning, agent-based investigation, and workflow orchestration.

---

## Key Features

### 1. E-Commerce Analytics Dashboard
- Order and revenue analysis
- Product category performance
- Customer review analysis
- Delivery performance monitoring
- Monthly order trends

### 2. Cart Abandonment Intelligence
- Synthetic shopping-session data generation
- Cart abandonment prediction
- Identification of possible abandonment factors
- Targeted intervention recommendations

### 3. Return Prediction Intelligence
- Simulated return-label generation
- Machine learning-based return-risk prediction
- Identification of potential return-risk factors
- Preventive business recommendations

### 4. Review Intelligence
- Review rating analysis
- Rating-based sentiment classification
- Keyword-based complaint categorisation
- Negative review investigation

### 5. Multi-Agent Investigation System

The project includes eight specialised agent roles:

| Agent | Responsibility |
|---|---|
| Customer Journey Detective | Reconstructs customer journeys |
| Cart Abandonment Investigator | Investigates cart abandonment |
| Return Prediction Agent | Analyses potential return risk |
| Review Intelligence Agent | Investigates customer feedback |
| Root Cause Investigator | Connects business problems |
| Intervention Strategy Agent | Ranks recommended actions |
| Experiment & Impact Agent | Simulates intervention impact |
| Autonomous Action Agent | Creates sandbox action records |

### 6. Agentic Workflow Orchestration
- LangGraph-based workflow orchestration
- Shared workflow state
- Conditional routing
- Human approval checkpoints
- Retry and error-handling mechanisms
- Integrated workflow reporting

### 7. Business Impact Simulator
- Baseline and intervention scenario comparison
- Estimated conversion improvement
- Revenue impact estimation
- Intervention cost analysis
- Scenario planning

### 8. Unified Command Center
- Central Streamlit application
- E-commerce analytics
- Review intelligence dashboard
- Business impact dashboard
- Interactive scenario planner
- Agent observability dashboard
- Agent trace explorer

### 9. Testing and Observability
- Pytest-based automated checks
- Workflow integration tests
- JSON report validation
- Agent execution trace reports
- Sandbox action audit records

---

## System Architecture

```text
             E-COMMERCE DATA
                    |
                    v
          DATA PROCESSING & EDA
                    |
                    v
           MACHINE LEARNING
             /          \
            v            v
     CART PREDICTION   RETURN PREDICTION
            \            /
             v          v
          SPECIALISED AGENTS
                    |
                    v
          ROOT CAUSE INVESTIGATION
                    |
                    v
          INTERVENTION STRATEGY
                    |
                    v
          EXPERIMENT & IMPACT
                    |
                    v
          HUMAN APPROVAL CHECKPOINT
                    |
                    v
          SANDBOX ACTION SIMULATION
                    |
                    v
          BUSINESS IMPACT REPORT
                    |
                    v
          STREAMLIT COMMAND CENTER
```

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python |
| Data Analysis | Pandas, NumPy |
| Visualisation | Plotly |
| Machine Learning | Scikit-learn |
| Database | PostgreSQL |
| Agent Orchestration | LangGraph |
| Dashboard | Streamlit |
| Testing | Pytest |
| Data Storage | CSV, JSON, Joblib |
| Development | VS Code, Git |

---

## Dataset Information

### Primary Dataset
Brazilian E-Commerce Public Dataset by Olist.

Source:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

### Secondary Dataset
Online Retail II Dataset.

Source:
https://archive.ics.uci.edu/dataset/502/online+retail+ii

### Synthetic Data

Additional synthetic datasets are generated for shopping sessions and return-risk modelling because the primary dataset does not provide complete browsing and verified product-return event data.

**Important data limitations:**
- Cart abandonment observations are synthetic.
- Return labels used for model development are simulated, not verified historical return records.
- Review sentiment is derived from review ratings.
- Complaint categories are assigned using keyword-based rules.

These limitations must be considered when interpreting model results and business recommendations.

---

## Project Structure

```text
RECLAIM-AI/
│
├── agents/
│   ├── customer_journey_agent.py
│   ├── cart_abandonment_agent.py
│   ├── return_prediction_agent.py
│   ├── review_intelligence_agent.py
│   ├── root_cause_investigator.py
│   ├── intervention_strategy_agent.py
│   ├── experiment_impact_agent.py
│   └── autonomous_action_agent.py
│
├── app/
│   ├── dashboard.py
│   ├── review_dashboard.py
│   ├── business_impact_dashboard.py
│   ├── scenario_planner.py
│   ├── reclaim_command_center.py
│   ├── agent_observability_dashboard.py
│   └── agent_trace_dashboard.py
│
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
│
├── database/
│
├── ml/
│   ├── models/
│   ├── train_cart_model.py
│   ├── train_return_model.py
│   ├── predict_cart.py
│   ├── predict_return.py
│   └── review_intelligence.py
│
├── orchestration/
│   ├── reclaim_workflow.py
│   ├── conditional_workflow.py
│   ├── human_approval.py
│   ├── reliable_workflow.py
│   ├── integrated_workflow.py
│   └── agent_trace_logger.py
│
├── simulator/
│
├── tests/
│   ├── test_reclaim_system.py
│   └── test_workflow_integration.py
│
├── docs/
├── logs/
├── requirements.txt
├── .gitignore
├── .env.example
├── main.py
└── README.md
```

*The structure above highlights the main project components. Individual filenames may evolve during development.*

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd RECLAIM-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment (Windows PowerShell)

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file using `.env.example` as a reference.

Do not upload passwords, API keys, or other secrets to GitHub.

### 6. Launch the Command Center

```bash
python -m streamlit run app/reclaim_command_center.py
```

---

## Running Individual Components

### Train the cart abandonment model

```bash
python -m ml.train_cart_model
```

### Train the return prediction model

```bash
python -m ml.train_return_model
```

### Generate cart predictions

```bash
python -m ml.predict_cart
```

### Generate return predictions

```bash
python -m ml.predict_return
```

### Run root cause investigation

```bash
python -m agents.root_cause_investigator
```

### Run the integrated workflow

```bash
python -m orchestration.integrated_workflow
```

### Run agent execution trace generation

```bash
python -m orchestration.agent_trace_logger
```

### Run automated tests

```bash
python -m pytest tests -v
```

Run individual components after generating their required input datasets and reports.

---

## Business Value

RECLAIM AI aims to help e-commerce businesses:

- Understand why customers abandon shopping carts.
- Identify potential product-return risks.
- Discover recurring customer complaints.
- Connect operational issues with customer behaviour.
- Recommend targeted interventions.
- Compare hypothetical business scenarios.
- Maintain human oversight over proposed actions.

### Example Business Scenario

Suppose customers abandon carts because delivery charges appear unexpectedly during checkout.

A conventional approach might offer discounts.

RECLAIM AI can instead recommend:

1. Display delivery charges earlier.
2. Improve delivery-cost transparency.
3. Monitor conversion changes.
4. Compare intervention outcomes against a control group.

The objective is to address the underlying customer friction rather than unnecessarily reducing product prices.

---

## Responsible AI and Safety

- Predictions are decision-support signals, not guaranteed outcomes.
- Synthetic and simulated results are clearly distinguished from observed data.
- Human approval is included before sandbox action execution.
- The autonomous action component generates simulated action records.
- The current implementation does not execute transactions or modify a real online store.

---

## Current Project Limitations

This is an evolving portfolio project.

Current limitations include:

- Synthetic cart event data.
- Simulated return labels.
- Rule-based review complaint categorisation.
- Illustrative business impact assumptions.
- Report-based agent orchestration and observability in several components.
- Sandbox rather than real-world autonomous execution.

The current project should be treated as an analytical and decision-support prototype, not a production-ready e-commerce deployment.

---

## Future Enhancements

- LLM-powered agent reasoning and tool integration.
- Real-time event ingestion.
- Advanced review NLP and multilingual analysis.
- Live e-commerce API integration.
- A/B testing with real customer data.
- Production-grade model monitoring.
- Docker-based deployment.
- Authentication and role-based access control.

---

## Author

Developed as an engineering and AI portfolio project.

**Project:** RECLAIM AI  
**Domain:** E-Commerce Analytics | Machine Learning | Agentic AI | Business Intelligence

---

## Disclaimer

This project is developed for educational, analytical, and demonstration purposes. Synthetic datasets and illustrative simulations are not evidence of actual business performance.

## 📸 Dashboard Preview

RECLAIM AI provides a unified command center for monitoring e-commerce performance, analysing customer behaviour, investigating returns, and evaluating AI-driven business interventions.

### 1. Command Center
![RECLAIM AI Command Center](docs/screenshots/command_center.png)

### 2. E-Commerce Analytics
![E-Commerce Analytics](docs/screenshots/ecommerce_analytics.png)

### 3. Review Intelligence
![Review Intelligence](docs/screenshots/review_intelligence.png)

### 4. Business Impact
![Business Impact](docs/screenshots/business_impact.png)

### 5. Scenario Planner
![Scenario Planner](docs/screenshots/scenario_planner.png)

### 6. Agent Observability
![Agent Observability](docs/screenshots/agent_observability.png)

### 7. Agent Trace Explorer
![Agent Trace Explorer](docs/screenshots/agent_trace_explorer.png)