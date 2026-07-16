import os
import logging
from typing import Dict, List
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

from api.models import (
    DebateRequest,
    DebateResponse,
    DebateMessageModel,
    FactCheckModel,
    JudgeResultModel,
    APIErrorResponse,
)
from workflow.debate_workflow import DebateWorkflow
from debate_state import DebateState

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")

app = FastAPI(
    title="Debate Engine API",
    description="A FastAPI backend to run multi-agent debate simulations using LangGraph and Gemini.",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
# In-memory storage for debates
debates_db: Dict[str, dict] = {}


def check_api_key():
    """Verify Gemini API key is configured."""
    key = os.getenv("GEMINI_API_KEY")
    return bool(key)


@app.get("/health", response_model=dict, tags=["Health"])
async def health_check():
    """
    Check server status and if the Gemini API model is configured correctly.
    """
    model_configured = check_api_key()
    return {
        "status": "healthy",
        "service": "debatecore-api",
        "model_configured": model_configured
    }


@app.post(
    "/api/v1/debates",
    response_model=DebateResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        500: {"model": APIErrorResponse},
        503: {"model": APIErrorResponse},
        400: {"model": APIErrorResponse},
        422: {"description": "Validation Error"}
    },
    tags=["Debate"]
)
async def create_debate(request: DebateRequest):
    """
    Start a new debate session with the user-provided topic, context and config.
    """
    # 1. Validate API Configuration
    if not check_api_key():
        logger.error("Missing GEMINI_API_KEY env variable on debate request.")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Gemini API Key is not configured on the server. Please set the GEMINI_API_KEY environment variable."
        )

    # 2. Extract and Validate topic
    topic = request.topic.strip()
    if not topic:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Debate topic cannot be empty or blank."
        )

    # 3. Instantiate Workflow
    workflow = DebateWorkflow()

    # 4. Execute Debate Workflow
    try:
        logger.info(f"Initiating debate workflow for topic: {topic}")
        final_state: DebateState = await workflow.run(
            topic=topic,
            context=request.context,
            run_config=request.config
        )
    except Exception as e:
        err_msg = str(e)
        logger.error("Debate workflow failed with exception: %s", err_msg, exc_info=True)
        # Check for model rate limits or availability issues
        if "429" in err_msg or "quota" in err_msg.lower() or "limit exceeded" in err_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MODEL_UNAVAILABLE"
            )
        # Hide internal file paths and return a generic error
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred during model execution. The debate simulation could not be completed."
        )

    # 5. Store result
    debate_id = final_state["debate_id"]
    debates_db[debate_id] = final_state

    # 6. Parse and serialize final response
    messages_out = [
        DebateMessageModel(
            speaker=msg["speaker"],
            content=msg["content"],
            validated=msg["validated"],
            stage=msg["stage"]
        )
        for msg in final_state.get("messages", [])
    ]

    verdict_raw = final_state.get("judge_verdict")
    verdict_out = None
    if verdict_raw and "winner" in verdict_raw:
        verdict_out = JudgeResultModel(
            winner=verdict_raw["winner"],
            justification=verdict_raw["justification"]
        )

    return DebateResponse(
        debate_id=debate_id,
        topic=final_state["debate_topic"],
        context=final_state.get("context"),
        config=request.config or request.config.model_construct(),  # default settings
        messages=messages_out,
        judge_verdict=verdict_out,
        status="completed"
    )


@app.get(
    "/api/v1/debates/{debate_id}",
    response_model=DebateResponse,
    responses={404: {"model": APIErrorResponse}},
    tags=["Debate"]
)
async def get_debate(debate_id: str):
    """
    Retrieve debate status and output for a given debate ID.
    """
    if debate_id not in debates_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Debate session with ID {debate_id} not found."
        )

    state = debates_db[debate_id]

    messages_out = [
        DebateMessageModel(
            speaker=msg["speaker"],
            content=msg["content"],
            validated=msg["validated"],
            stage=msg["stage"]
        )
        for msg in state.get("messages", [])
    ]

    verdict_raw = state.get("judge_verdict")
    verdict_out = None
    if verdict_raw and "winner" in verdict_raw:
        verdict_out = JudgeResultModel(
            winner=verdict_raw["winner"],
            justification=verdict_raw["justification"]
        )

    from api.models import DebateRunConfig
    config_dict = state.get("run_config", {})

    return DebateResponse(
        debate_id=state["debate_id"],
        topic=state["debate_topic"],
        context=state.get("context"),
        config=DebateRunConfig(**config_dict),
        messages=messages_out,
        judge_verdict=verdict_out,
        status="completed"
    )


@app.get(
    "/api/v1/debates/{debate_id}/messages",
    response_model=List[DebateMessageModel],
    responses={404: {"model": APIErrorResponse}},
    tags=["Debate Detail"]
)
async def get_debate_messages(debate_id: str):
    """
    Retrieve message list for a debate session.
    """
    if debate_id not in debates_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Debate session with ID {debate_id} not found."
        )

    state = debates_db[debate_id]
    messages_out = [
        DebateMessageModel(
            speaker=msg["speaker"],
            content=msg["content"],
            validated=msg["validated"],
            stage=msg["stage"]
        )
        for msg in state.get("messages", [])
    ]
    return messages_out


@app.get(
    "/api/v1/debates/{debate_id}/fact-checks",
    response_model=List[FactCheckModel],
    responses={404: {"model": APIErrorResponse}},
    tags=["Debate Detail"]
)
async def get_debate_fact_checks(debate_id: str):
    """
    Retrieve fact-check details for a debate session.
    """
    if debate_id not in debates_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Debate session with ID {debate_id} not found."
        )

    state = debates_db[debate_id]
    checks_out = [
        FactCheckModel(
            binary_score=check["binary_score"],
            justification=check["justification"]
        )
        for check in state.get("fact_checks", [])
    ]
    return checks_out


@app.get(
    "/api/v1/debates/{debate_id}/logs",
    response_model=List[str],
    responses={404: {"model": APIErrorResponse}},
    tags=["Debate Detail"]
)
async def get_debate_logs(debate_id: str):
    """
    Retrieve server execution logs for a debate session.
    """
    if debate_id not in debates_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Debate session with ID {debate_id} not found."
        )

    state = debates_db[debate_id]
    return state.get("logs", [])
