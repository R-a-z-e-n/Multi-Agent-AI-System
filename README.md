# 🤖 Multi-Agent AI System – Task Automation Demo

## 📌 Overview
This project demonstrates a **multi-agent AI system** where specialized agents collaborate to achieve a shared goal.  
It uses a **message bus + blackboard architecture** to coordinate tasks, handle dependencies, and produce a final structured output.  
A **Gradio UI** is included so you can interactively enter goals and see both agent logs and the final report.

---

## 🧩 Agent Roles & Capabilities

### PlannerAgent
- Breaks down a high-level goal into subtasks.
- Defines dependencies (e.g., Analysis depends on Research).
- Stores the plan in shared memory and notifies the Orchestrator.

### ResearchAgent
- Simulates gathering raw information (from guides, notes, metrics).
- Produces unstructured data for downstream agents.
- Stores raw artifacts in the blackboard.

### AnalysisAgent
- Reads ResearchAgent’s raw data.
- Extracts themes, KPIs, and structured insights.
- Produces an outline for the WriterAgent.

### WriterAgent
- Composes the final report from analysis.
- Formats content into markdown sections (Executive Summary, Themes, KPIs, Outline, Next Steps).
- Stores the final report in the blackboard.

### Orchestrator
- Coordinates all agents and ensures tasks run in the correct order.
- Handles retries if tasks are blocked.
- Collects the final output and makes it available to the UI.

---

## ⚙️ Tech Stack
- **Python 3.9+**
- **Gradio** – interactive web UI
- **Standard libraries** – `dataclasses`, `uuid`, `time`

---

## 🚀 Features
- Modular agent design (easy to extend with new agents).
- Blackboard + message bus for communication.
- Dependency management (tasks only run when prerequisites are complete).
- Logs of agent actions for transparency.
- Interactive Gradio interface for entering goals and viewing outputs.

---

---

## 🖥️ How to Run
1. Install dependencies:
   ```bash
   pip install gradio
Run the Gradio app:

bash
python app.py
Open the local URL provided by Gradio.

Enter a goal (e.g., "Generate automation strategy report").

Click Run Workflow.

View:

Agent Logs: step-by-step collaboration.

Final Report: synthesized output.

🎮 Example Prompts
Try entering these goals in the Gradio UI:

"Generate automation strategy report for a multi-agent system"

"Summarize market trends for AI startups"

"Create a performance improvement plan for delivery operations"

"Draft a research outline on sustainable AI practices"

"Produce a report on customer support automation using agents"

📊 Example Output
Agent Logs:
[12:00:01] Orchestrator starting workflow for goal: Generate automation strategy report
[12:00:01] PlannerAgent -> Orchestrator [PLAN_READY]
[12:00:02] ResearchAgent stored raw data at artifact.t1.raw
[12:00:03] AnalysisAgent stored insights at artifact.t2.analysis
[12:00:04] WriterAgent stored final report at artifact.t3.report

Final Report:

Code
# Multi-Agent Report
## Themes
- Modularity
- Caching
- Reliability
## Outline
- System Overview
- Performance
- KPIs
## Next Steps
- Add data connectors
- Introduce observability
- Scale agent pool

  ⚠️ Disclaimer
This project is a demo for educational purposes.
It does not perform real research or analysis — outputs are simulated.
Extend agents with real connectors (APIs, databases) for production use.

👨‍💻 Contributors
Mohammad Razeen Iqbal – Strategic  AI Product Manager & Systems Architect
