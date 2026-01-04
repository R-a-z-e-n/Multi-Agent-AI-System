# Install Gradio if not already
# !pip install gradio

import time
import uuid
import gradio as gr
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field



@dataclass
class Message:
    id: str
    sender: str
    recipient: str
    type: str
    payload: Dict[str, Any]
    timestamp: float = field(default_factory=time.time)

class MessageBus:
    def __init__(self):
        self.queue: List[Message] = []
    def send(self, msg: Message):
        self.queue.append(msg)
    def receive_for(self, agent_name: str) -> List[Message]:
        inbox = [m for m in self.queue if m.recipient == agent_name]
        self.queue = [m for m in self.queue if m.recipient != agent_name]
        return inbox

class Blackboard:
    def __init__(self):
        self.storage: Dict[str, Any] = {}
        self.logs: List[str] = []
    def write(self, key: str, value: Any):
        self.storage[key] = value
    def read(self, key: str, default=None):
        return self.storage.get(key, default)
    def log(self, text: str):
        stamp = time.strftime("%H:%M:%S", time.localtime())
        entry = f"[{stamp}] {text}"
        self.logs.append(entry)



class BaseAgent:
    def __init__(self, name: str, bus: MessageBus, board: Blackboard):
        self.name = name
        self.bus = bus
        self.board = board
    def send(self, recipient: str, type_: str, payload: Dict[str, Any]):
        msg = Message(
            id=str(uuid.uuid4()),
            sender=self.name,
            recipient=recipient,
            type=type_,
            payload=payload
        )
        self.bus.send(msg)
        self.board.log(f"{self.name} -> {recipient} [{type_}]")
    def handle(self, msg: Message):
        raise NotImplementedError



class PlannerAgent(BaseAgent):
    def handle(self, msg: Message):
        if msg.type != "PLAN_REQUEST":
            return
        goal = msg.payload.get("goal", "")
        plan = {
            "tasks": [
                {"id": "t1", "name": "Research", "depends_on": [], "agent": "ResearchAgent"},
                {"id": "t2", "name": "Analysis", "depends_on": ["t1"], "agent": "AnalysisAgent"},
                {"id": "t3", "name": "WriteReport", "depends_on": ["t2"], "agent": "WriterAgent"},
            ]
        }
        self.board.write("plan", plan)
        self.board.log(f"Planner created plan for goal: {goal}")
        self.send("Orchestrator", "PLAN_READY", {"plan_key": "plan"})

class ResearchAgent(BaseAgent):
    def handle(self, msg: Message):
        if msg.type != "EXECUTE_TASK":
            return
        task_id = msg.payload["task_id"]
        raw_data = [
            {"source": "guides", "text": "Best practices: modular architecture, caching, retries."},
            {"source": "notes", "text": "Users value latency < 300ms and clear status updates."},
        ]
        artifact_key = f"artifact.{task_id}.raw"
        self.board.write(artifact_key, raw_data)
        self.board.log(f"ResearchAgent stored raw data at {artifact_key}")
        self.send("Orchestrator", "TASK_DONE", {"task_id": task_id, "artifact_key": artifact_key})

class AnalysisAgent(BaseAgent):
    def handle(self, msg: Message):
        if msg.type != "EXECUTE_TASK":
            return
        task_id = msg.payload["task_id"]
        raw_key = f"artifact.t1.raw"
        raw_data = self.board.read(raw_key, [])
        themes = ["Modularity", "Caching", "Reliability"]
        outline = {"sections": ["System Overview", "Performance", "KPIs"]}
        artifact_key = f"artifact.{task_id}.analysis"
        self.board.write(artifact_key, {"themes": themes, "outline": outline})
        self.board.log(f"AnalysisAgent stored insights at {artifact_key}")
        self.send("Orchestrator", "TASK_DONE", {"task_id": task_id, "artifact_key": artifact_key})

class WriterAgent(BaseAgent):
    def handle(self, msg: Message):
        if msg.type != "EXECUTE_TASK":
            return
        task_id = msg.payload["task_id"]
        analysis_key = f"artifact.t2.analysis"
        analysis = self.board.read(analysis_key)
        report = "# Multi-Agent Report\n"
        report += "## Themes\n" + "\n".join(f"- {t}" for t in analysis["themes"])
        report += "\n## Outline\n" + "\n".join(f"- {s}" for s in analysis["outline"]["sections"])
        artifact_key = f"artifact.{task_id}.report"
        self.board.write(artifact_key, report)
        self.board.log(f"WriterAgent stored final report at {artifact_key}")
        self.send("Orchestrator", "TASK_DONE", {"task_id": task_id, "artifact_key": artifact_key})



class Orchestrator(BaseAgent):
    def __init__(self, name, bus, board, agents):
        super().__init__(name, bus, board)
        self.agents = agents
        self.task_status = {}
        self.task_artifacts = {}
    def start(self, goal: str):
        self.send("PlannerAgent", "PLAN_REQUEST", {"goal": goal})
    def handle(self, msg: Message):
        if msg.type == "PLAN_READY":
            plan = self.board.read("plan")
            for t in plan["tasks"]:
                self.task_status[t["id"]] = "PENDING"
            self._schedule(plan)
        elif msg.type == "TASK_DONE":
            tid = msg.payload["task_id"]
            self.task_status[tid] = "DONE"
            self.task_artifacts[tid] = msg.payload["artifact_key"]
            plan = self.board.read("plan")
            self._schedule(plan)
    def _schedule(self, plan):
        for t in plan["tasks"]:
            tid = t["id"]
            if self.task_status[tid] == "PENDING":
                deps = t.get("depends_on", [])
                if all(self.task_status.get(d) == "DONE" for d in deps):
                    self.send(t["agent"], "EXECUTE_TASK", {"task_id": tid, "task_name": t["name"], "depends_on": deps})
                    self.task_status[tid] = "IN_PROGRESS"
    def final_output(self):
        return self.board.read("artifact.t3.report")


def run_workflow(goal: str):
    bus = MessageBus()
    board = Blackboard()
    planner = PlannerAgent("PlannerAgent", bus, board)
    researcher = ResearchAgent("ResearchAgent", bus, board)
    analyst = AnalysisAgent("AnalysisAgent", bus, board)
    writer = WriterAgent("WriterAgent", bus, board)
    orchestrator = Orchestrator("Orchestrator", bus, board, {
        "PlannerAgent": planner,
        "ResearchAgent": researcher,
        "AnalysisAgent": analyst,
        "WriterAgent": writer
    })
    orchestrator.start(goal)
    agents = {
        "PlannerAgent": planner,
        "ResearchAgent": researcher,
        "AnalysisAgent": analyst,
        "WriterAgent": writer,
        "Orchestrator": orchestrator
    }
    start = time.time()
    while time.time() - start < 5:
        for agent_name, agent in agents.items():
            inbox = bus.receive_for(agent_name)
            for msg in inbox:
                agent.handle(msg)
        if orchestrator.final_output():
            break
        time.sleep(0.05)
    logs = "\n".join(board.logs)
    report = orchestrator.final_output() or "No report generated."
    return logs, report



def interface_fn(goal):
    logs, report = run_workflow(goal)
    return logs, report

with gr.Blocks() as demo:
    gr.Markdown("#  Multi-Agent AI System Demo")
    goal_input = gr.Textbox(label="Enter Goal", placeholder="e.g., Generate automation strategy report")
    run_btn = gr.Button("Run Workflow")
    logs_output = gr.Textbox(label="Agent Logs", lines=15)
    report_output = gr.Textbox(label="Final Report", lines=15)
    run_btn.click(interface_fn, inputs=goal_input, outputs=[logs_output, report_output])

demo.launch()
