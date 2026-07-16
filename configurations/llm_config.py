import os
from dataclasses import dataclass

@dataclass
class GeminiLLMConfig:
    """
    A data class to store configuration details for Gemini models.

    Attributes:
        model_name (str): The name of the Gemini model to use.
        google_api_key (str): The API key for authenticating with the Gemini service.
    """
    model_name: str
    google_api_key: str

LLMConfig = GeminiLLMConfig

# Gemini config map
llm_config_map = {
    "gemini-3.5-flash": GeminiLLMConfig(
        model_name="gemini-3.5-flash",
        google_api_key=os.getenv("GEMINI_API_KEY"),
    ),
}
