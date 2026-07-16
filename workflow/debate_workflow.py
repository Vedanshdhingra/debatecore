# pyrefly: ignore [missing-import]
import uuid
from langgraph.graph import StateGraph, END
from debate_state import DebateState
from api.models import DebateRunConfig
from nodes.pro_debater_node import ProDebaterNode
from nodes.con_debater_node import ConDebaterNode
from nodes.debate_moderator_node import DebateModeratorNode
from nodes.fact_checker_node import FactCheckNode
from nodes.fact_check_router_node import FactCheckRouterNode
from nodes.judge_node import JudgeNode
from configurations.llm_config import llm_config_map

class DebateWorkflow:

    def _initialize_workflow(self) -> StateGraph:
        workflow = StateGraph(DebateState)
        # Nodes
        workflow.add_node("pro_debater_node", ProDebaterNode(llm_config_map["gemini-3.5-flash"]))
        workflow.add_node("con_debater_node", ConDebaterNode(llm_config_map["gemini-3.5-flash"]))
        workflow.add_node("fact_check_node", FactCheckNode())
        workflow.add_node("fact_check_router_node", FactCheckRouterNode())
        workflow.add_node("debate_moderator_node", DebateModeratorNode())
        workflow.add_node("judge_node", JudgeNode(llm_config_map["gemini-3.5-flash"]))

        # Entry point
        workflow.set_entry_point("pro_debater_node")

        # Flow
        workflow.add_edge("pro_debater_node", "fact_check_node")
        workflow.add_edge("con_debater_node", "fact_check_node")
        workflow.add_edge("fact_check_node", "fact_check_router_node")
        workflow.add_edge("judge_node", END)
        return workflow

    async def run(
        self,
        topic: str,
        context: str | None = None,
        run_config: DebateRunConfig | None = None,
    ) -> DebateState:
        stripped_topic = topic.strip() if topic else ""
        if not stripped_topic:
            raise ValueError("Topic cannot be blank.")

        if run_config is None:
            run_config = DebateRunConfig()

        workflow = self._initialize_workflow()
        graph = workflow.compile()

        initial_state = {
            "debate_id": str(uuid.uuid4()),
            "debate_topic": stripped_topic,
            "context": context or "",
            "run_config": run_config.model_dump(),
            "positions": {
                "pro": "In favor of the topic",
                "con": "Against the topic"
            },
            "stage": "opening",
            "speaker": "pro",
            "messages": [],
            "times_pro_fact_checked": 0,
            "times_con_fact_checked": 0,
            "fact_checks": [],
            "logs": [],
        }

        final_state = await graph.ainvoke(initial_state, config={"recursion_limit": 50})
        return final_state

