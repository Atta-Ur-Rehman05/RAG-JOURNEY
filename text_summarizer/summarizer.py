"""LangChain-based text summarization using Google GenAI via init_chat_model."""

import os

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

from prompts import create_summary_prompt


DEFAULT_MODEL = "gemini-3.5-flash-lite"
FALLBACK_MODELS = ("gemini-3.1-flash-lite", "gemini-3.1-flash-lite")


class SummarizationError(Exception):
    """Raised when the model cannot generate a summary."""


def _is_transient_capacity_error(error: Exception) -> bool:
    """Return True for temporary Gemini availability or rate-limit errors."""
    message = str(error).lower()
    return any(
        token in message
        for token in ("503", "unavailable", "high demand", "429", "resource_exhausted")
    )


def _format_api_error(error: Exception, model_name: str) -> str:
    """Turn an API or network exception into a clear user-facing error message."""
    message = str(error).lower()
    if any(token in message for token in ("503", "unavailable", "high demand")):
        return (
            f"Gemini model '{model_name}' is temporarily unavailable due to high "
            "demand. Please try again in a moment."
        )
    if any(token in message for token in ("429", "resource_exhausted", "quota", "rate limit")):
        return (
            f"Gemini API rate limit or quota exceeded for '{model_name}'. "
            "Please wait a moment or check your API quota."
        )
    if any(token in message for token in ("401", "403", "api_key_invalid", "api key not valid", "permission_denied")):
        return "Gemini API authentication failed. Check that GEMINI_API_KEY in .env is valid."
    if any(token in message for token in ("404", "not_found")):
        return f"Gemini model '{model_name}' was not found or is not enabled for your API key."
    return f"Could not generate summary with '{model_name}': {error}"


def _extract_response_text(content: object) -> str:
    """Extract plain text from a string or structured content-block list."""
    if isinstance(content, str):
        return content.strip()

    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("type") == "text":
                text_value = block.get("text")
                if isinstance(text_value, str):
                    parts.append(text_value)
        return "".join(parts).strip()

    return ""


def summarize_text(text: str, style: str, length: str) -> str:
    """Summarize text with a Google GenAI model using the selected prompt."""
    if not text or not text.strip():
        raise ValueError("Please enter some text to summarize.")

    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key or api_key == "your_gemini_api_key":
        raise SummarizationError(
            "Gemini API key is missing. Add your key to the GEMINI_API_KEY "
            "setting in the .env file."
        )

    model_name = os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL
    candidate_models = list(dict.fromkeys((model_name, *FALLBACK_MODELS)))

    messages = create_summary_prompt(style, length).format_messages(text=text.strip())

    response = None
    last_error: Exception | None = None
    last_model = model_name

    for candidate in candidate_models:
        try:
            model = init_chat_model(
                model=f"google_genai:{candidate}",
                temperature=0,
                google_api_key=api_key,
            )
            response = model.invoke(messages)
            break
        except Exception as error:
            last_error = error
            last_model = candidate
            if _is_transient_capacity_error(error):
                continue
            raise SummarizationError(_format_api_error(error, candidate)) from error

    if response is None:
        assert last_error is not None
        raise SummarizationError(_format_api_error(last_error, last_model)) from last_error

    summary = _extract_response_text(response.content)
    if not summary:
        raise SummarizationError("The model returned an empty or unsupported response.")

    return summary


if __name__ == "__main__":
    model = init_chat_model(
        model="google_genai:gemini-3.5-flash",
        temperature=0,
    )
    response = model.invoke("what is python.")
    print(response.content)
