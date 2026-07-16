from typing import List, Optional
from pydantic import BaseModel, Field, field_validator

class DebateRunConfig(BaseModel):
    max_fact_check_retries: int = Field(default=3, ge=0, le=5)
    max_argument_words: int = Field(default=500, ge=100, le=1000)
    language: str = Field(default="English")
    include_fact_checks: bool = Field(default=True)
    judge_enabled: bool = Field(default=True)

class DebateRequest(BaseModel):
    topic: str = Field(..., min_length=5, max_length=500)
    context: Optional[str] = Field(default=None, max_length=2000)
    config: Optional[DebateRunConfig] = Field(default_factory=DebateRunConfig)

    @field_validator("topic")
    @classmethod
    def validate_topic_non_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("Topic must not be blank or only whitespace.")
        return stripped

class DebateMessageModel(BaseModel):
    speaker: str
    content: str
    validated: bool
    stage: str

class FactCheckModel(BaseModel):
    binary_score: str
    justification: str

class JudgeResultModel(BaseModel):
    winner: str
    justification: str

class DebateResponse(BaseModel):
    debate_id: str
    topic: str
    context: Optional[str]
    config: DebateRunConfig
    messages: List[DebateMessageModel]
    judge_verdict: Optional[JudgeResultModel] = None
    status: str

class APIErrorResponse(BaseModel):
    detail: str
