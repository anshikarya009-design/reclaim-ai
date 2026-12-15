# RECLAIM AI
### Agentic AI for E-Commerce Returns, Cart Abandonment & Customer Intelligence

**Investigate. Predict. Recommend. Evaluate. Act with Approval.**

RECLAIM AI is an Agentic AI-powered e-commerce intelligence platform designed to help businesses investigate customer journey issues, understand cart abandonment patterns, identify potential return risks, and develop targeted intervention strategies.

It combines specialist AI agents, data analytics, workflow orchestration, business impact evaluation, and interactive dashboards into one unified decision-support system.

---

## 📊 Project Presentation

**[📥 View / Download the RECLAIM AI Professional 10-Slide PowerPoint Presentation](docs/RECLAIM_AI_Project_Presentation.pptx)**

Explore the project's business problem, proposed solution, system architecture, eight AI agents, workflow, dashboards, business value, technology stack, and future scope.

---

## 📸 Dashboard Preview

RECLAIM AI includes seven interactive Streamlit dashboard pages.

### 1. Command Center

![RECLAIM AI Command Center](docs/screenshots/command_center.png)

### 2. E-Commerce Analytics

![E-Commerce Analytics Dashboard](docs/screenshots/ecommerce_analytics.png)

### 3. Review Intelligence

![Review Intelligence Dashboard](docs/screenshots/review_intelligence.png)

### 4. Business Impact

![Business Impact Dashboard](docs/screenshots/business_impact.png)

### 5. Scenario Planner

![Scenario Planner](docs/screenshots/scenario_planner.png)

### 6. Agent Observability

![Agent Observability Dashboard](docs/screenshots/agent_observability.png)

### 7. Agent Trace Explorer

![Agent Trace Explorer](docs/screenshots/agent_trace_explorer.png)

---

## 🎯 Business Problem

E-commerce businesses face several interconnected challenges:

- **Cart abandonment:** Customers leave before completing purchases.
- **Product returns:** Returns increase operational costs and reverse-logistics workload.
- **Fragmented customer insights:** Orders, products, reviews, and delivery information are often analysed separately.
- **Delayed investigations:** Manual analysis can make it difficult to identify recurring problems quickly.
- **Ineffective interventions:** Generic discounts and responses may not address the actual cause of customer friction.

RECLAIM AI aims to connect these signals and support more informed business decisions.

---

## 💡 Proposed Solution

RECLAIM AI uses a coordinated team of specialist agents to transform e-commerce data into actionable intelligence.

### Core workflow

1. **Data Ingestion** – Load and process e-commerce information.
2. **Investigation** – Examine customer journeys, reviews, abandonment patterns, and potential return risks.
3. **Root Cause Analysis** – Connect evidence to likely operational and customer experience issues.
4. **Intervention Strategy** – Generate targeted recommendations.
5. **Experiment Evaluation** – Analyse scenarios and estimate potential business impact.
6. **Controlled Actions** – Prepare actions for human review and approval.

**Core principle:** AI recommends; humans remain in control of consequential actions.

---

## 🤖 Eight Specialist AI Agents

| Agent | Responsibility |
|---|---|
| Customer Journey Detective | Connects customer and order journey signals. |
| Cart Abandonment Investigator | Examines likely cart abandonment drivers. |
| Return Prediction Agent | Estimates potential return risk. |
| Review Intelligence Agent | Extracts useful themes and signals from customer reviews. |
| Root Cause Investigator | Connects evidence to likely underlying causes. |
| Intervention Strategy Agent | Recommends targeted intervention strategies. |
| Experiment & Impact Agent | Supports scenario evaluation and impact analysis. |
| Autonomous Action Agent | Prepares controlled actions for approval. |

Together, these agents support a connected investigation-to-recommendation workflow.

---

## 🏗️ System Architecture

RECLAIM AI follows a modular architecture:

**1. Data Layer**
- Olist Brazilian E-Commerce Public Dataset
- PostgreSQL
- pandas
- SQLAlchemy

**2. Intelligence Layer**
- Eight specialist agents
- Predictive and analytical components
- Review and root-cause intelligence
- Intervention strategy generation

**3. Orchestration Layer**
- LangGraph
- Coordinated agent workflows
- Structured outputs and workflow traces

**4. Application Layer**
- Streamlit
- Plotly
- Interactive dashboards
- Business impact reports
- Scenario planning and observability

**5. Governance Layer**
- Agent execution monitoring
- Trace exploration
- Human-reviewed actions
- Scenario and experiment evaluation

---

## 📈 Dashboard Modules

| Dashboard | Key Features |
|---|---|
| Command Center | Unified project overview |
| E-Commerce Analytics | Orders, customers, products, reviews, and delivery trends |
| Review Intelligence | Customer feedback and review insights |
| Business Impact | Estimated business impact indicators |
| Scenario Planner | What-if analysis and intervention scenarios |
| Agent Observability | Agent execution summaries |
| Agent Trace Explorer | Workflow trace inspection and downloadable reports |

The dashboards use a consistent blue-and-white visual theme.

---

## ⚙️ Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Processing | pandas |
| Database | PostgreSQL |
| Database Integration | SQLAlchemy |
| AI Orchestration | LangGraph |
| Machine Learning | scikit-learn |
| Dashboard Development | Streamlit |
| Data Visualization | Plotly |
| Testing | pytest |
| Version Control | Git and GitHub |

---

## 📂 Project Structure

```text
RECLAIM-AI/
│
├── agents/
│   ├── autonomous_action_agent.py
│   ├── cart_abandonment_agent.py
│   ├── customer_journey_agent.py
│   ├── experiment_impact_agent.py
│   ├── intervention_strategy_agent.py
│   ├── return_prediction_agent.py
│   ├── review_intelligence_agent.py
│   └── root_cause_investigator.py
│
├── app/
│   ├── dashboard.py
│   ├── reclaim_command_center.py
│   ├── command_center_home.py
│   ├── review_dashboard.py
│   ├── business_impact_dashboard.py
│   ├── scenario_planner.py
│   ├── agent_observability_dashboard.py
│   └── agent_trace_dashboard.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── database/
│   └── db_connection.py
│
├── docs/
│   ├── screenshots/
│   │   ├── command_center.png
│   │   ├── ecommerce_analytics.png
│   │   ├── review_intelligence.png
│   │   ├── business_impact.png
│   │   ├── scenario_planner.png
│   │   ├── agent_observability.png
│   │   └── agent_trace_explorer.png
│   │
│   ├── PROJECT_SHOWCASE.md
│   └── RECLAIM_AI_Project_Presentation.pptx
│
├── ml/
├── orchestration/
├── simulator/
├── tests/
│
├── README.md
├── requirements.txt
└── .gitignore
```

*This is a high-level project structure; additional files and subfolders are present in the repository.*

---

## 🚀 Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/anshikarya009-design/reclaim-ai.git
```

### 2. Navigate to the project

```bash
cd reclaim-ai
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root and configure your PostgreSQL connection:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=reclaim_ai
DB_USER=your_postgresql_username
DB_PASSWORD=your_postgresql_password
```

Use your own local database credentials. Do not upload `.env` or database passwords to GitHub.

### 7. Launch the application

```bash
streamlit run app/reclaim_command_center.py
```

The Streamlit application will open in your browser.

---

## 📊 Dataset and Data Integrity

RECLAIM AI uses the **Brazilian E-Commerce Public Dataset by Olist** as its primary real-world data foundation.

The dataset provides information such as:

- Orders and order items
- Customer information
- Product information
- Customer reviews
- Delivery-related information

### Important simulation disclosure

The original Olist dataset does not provide verified product-return labels or complete cart and browsing event logs.

Therefore:

- Return-related signals and scenarios are simulated where source data is unavailable.
- Cart abandonment scenarios are simulated.
- Related impact outputs are illustrative estimates.
- These estimates must not be interpreted as verified production results or guaranteed business improvements.

This distinction is important when evaluating the project's predictive and business impact capabilities.

---

## 📌 Business Value

RECLAIM AI demonstrates how agentic workflows can support e-commerce operations through:

- Earlier identification of potential customer and operational issues.
- More structured customer journey investigations.
- Evidence-based intervention recommendations.
- Scenario-based business impact evaluation.
- Human-reviewed and controlled action workflows.
- Improved visibility into agent execution and outputs.

The platform is designed as a decision-support prototype, not a claim of proven production ROI.

---

## 🔮 Future Scope

Potential future enhancements include:

- Integration with live e-commerce platforms and browsing events.
- Training and validation using verified return and cart-abandonment labels.
- Secure API integration and production deployment.
- Real-time event processing.
- Controlled A/B testing with actual business outcomes.
- Advanced agent evaluation and monitoring.
- Stronger authentication, governance, and audit controls.

---

## 🎓 Project Objective

The objective of RECLAIM AI is to demonstrate the practical application of Agentic AI, machine learning, data analytics, and workflow orchestration to complex e-commerce business problems.

It showcases how multiple specialised agents can collaborate to investigate customer behaviour, generate recommendations, evaluate scenarios, and support controlled decision-making.

---

## 👩‍💻 Author

**Anshika Arya**

Mechanical Engineering  
JSS Academy of Technical Education, Noida

**Project:** RECLAIM AI – Agentic AI for E-Commerce Intelligence

**GitHub Repository:**  
https://github.com/anshikarya009-design/reclaim-ai

---

⭐ If you find this project interesting, feel free to explore the repository and its implementation.