import textwrap
from typing import Dict, Any
# pyrefly: ignore [missing-import]
from langchain_google_genai import ChatGoogleGenerativeAI
from debate_state import DebateState
from configurations.debate_constants import SPEAKER_PRO, SPEAKER_CON
import os
from utils import create_debate_message
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
from pydantic import BaseModel, Field
import logging

load_dotenv()

class FactCheck(BaseModel):
    """
    Pydantic model for the fact checking the claims made by debaters.

    Attributes:
        binary_score (str): 'yes' if the claim is verifiable and truthful, 'no' otherwise.
    """

    binary_score: str = Field(
        description="Indicates if the claim is verifiable and truthful. 'yes' or 'no'."
    )
    justification: str = Field(
        description="Explanation of the reasoning behind the score."
    )

class FactCheckNode:
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash",
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.0
        )
        self.logger = logging.getLogger(self.__class__.__name__)
        self._configure_rich_logger() 


    def _configure_rich_logger(self):
        """Initialize rich logging for standalone nodes"""
        from rich.console import Console
        from rich.logging import RichHandler
        
        console = Console(width=100)
        handler = RichHandler(
            console=console,
            show_time=True,
            show_level=True,
            markup=True,
            show_path=False
        )
        self.logger.addHandler(handler)
        self.logger.propagate = False

    def __call__(self, state: DebateState) -> Dict[str, Any]:
        messages = state.get("messages", [])
        last_message = messages[-1]
        claim = last_message["content"]
        speaker = last_message["speaker"]
        stage = state["stage"]

        run_config = state.get("run_config", {})
        include_fact_checks = run_config.get("include_fact_checks", True)
        debate_topic = state.get("debate_topic", "")
        context = state.get("context", "")
        language = run_config.get("language", "English")

        if not include_fact_checks:
            self.logger.info(f"[green]✅ Verified (Fact checking skipped by configuration)[/]")
            if "logs" in state:
                state["logs"].append("Fact checking skipped by configuration.")
            last_message["validated"] = True
            return {
                "messages": messages,
                "validated": True
            }

        self.logger.info(
            f"[bold red]Fact-Checking {speaker.upper()}'s {stage.title()} Claim:[/]\n"
            f"[dim]{textwrap.shorten(claim, width=150, placeholder='...')}[/]"
        )
        if "logs" in state:
            state["logs"].append(f"Fact-checking {speaker.upper()}'s {stage} claim: \"{textwrap.shorten(claim, width=60, placeholder='...')}\"")

        structured_llm = self.llm.with_structured_output(FactCheck)
        
        prompt = (
            f"Consider the following statement from a debate on the topic: \"{debate_topic}\".\n"
            f"Context: {context}\n"
            f"Language of debate: {language}\n\n"
            f"If the statement contains numbers, or figures from studies, fact-check it.\n\n"
            f"Statement:\n\"{claim}\"\n\n"
            f"Reply clearly whether any numbers or studies might be inaccurate or hallucinated, and why. "
            f"Perform the analysis in {language}.\n\n"
            f"If the statement doesn't contain references to studies or numbers cited, just consider it successfully fact-checked, with a 'yes' score.\n\n"
        )
        
        parsed_result = structured_llm.invoke(prompt)

        result = parsed_result.binary_score
        justification = parsed_result.justification
        
        fact_check_detail = {
            "speaker": speaker,
            "claim": claim,
            "binary_score": result,
            "justification": justification,
            "stage": stage
        }
        fact_checks = state.get("fact_checks", []) + [fact_check_detail]
        
        if result.lower() == "yes":
            self.logger.info(f"[green]✅ Verified[/]\n"f"[dim]{justification}[/]")
            if "logs" in state:
                state["logs"].append(f"Fact-check VERIFIED {speaker.upper()}'s claim. Justification: {justification}")
            last_message["validated"] = True
            return {
                "messages": messages,
                "validated": True,
                "fact_checks": fact_checks
            }
        else:
            self.logger.info(f"[red]❌ Disputed[/]\n"f"[bold]Reason:[/] {justification}\n"f"[yellow]⚠ {speaker.upper()} now has {state.get(f'times_{speaker}_fact_checked', 0) + 1}/3 failed checks[/]")
            if "logs" in state:
                state["logs"].append(f"Fact-check DISPUTED {speaker.upper()}'s claim. Reason: {justification}")
            fact_checker_msg = create_debate_message(
                speaker="fact_checker",
                content=result,
                stage=state["stage"]
            )
            if speaker == SPEAKER_PRO:
                return {
                    "messages": messages + [fact_checker_msg],
                    "validated": False,
                    "times_pro_fact_checked": state.get("times_pro_fact_checked", 0) + 1,
                    "fact_checks": fact_checks
                }
            elif speaker == SPEAKER_CON:
                return {
                    "messages": messages + [fact_checker_msg],
                    "validated": False,
                    "times_con_fact_checked": state.get("times_con_fact_checked", 0) + 1,
                    "fact_checks": fact_checks
                }
