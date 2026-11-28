from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel
from pydantic import ValidationError

from config import get_api_key, get_model_name
from prompts import build_standard_prompt, build_custom_prompt
from schemas import ClassificationResult, STANDARD_CATEGORIES


def _get_llm() -> BaseChatModel:
    """
    Initializes and returns the Gemini chat model instance using LangChain's init_chat_model
    configured with the user's API credentials and target model.
    """
    return init_chat_model(
        model=get_model_name(),
        model_provider="google_genai",
        google_api_key=get_api_key(),
        temperature=0.1,
    )


def classify_text(text: str) -> ClassificationResult:
    """
    Classifies input text into one of the standard categories:
    Positive, Negative, Neutral, Question, Complaint, or Uncertain.

    Args:
        text: The input string to classify.

    Returns:
        ClassificationResult: Validated Pydantic model with classification fields.

    Raises:
        ValueError: If input is empty or validation against allowed categories fails.
    """
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    llm = _get_llm()
    prompt = build_standard_prompt()
    chain = prompt | llm.with_structured_output(ClassificationResult)

    raw_result = chain.invoke({"text": text.strip()})

    result = ClassificationResult(**raw_result) if isinstance(raw_result, dict) else raw_result
    result.validate_category_in_allowed(STANDARD_CATEGORIES)
    return result


def classify_text_custom(text: str, categories: list[str]) -> ClassificationResult:
    """
    Classifies input text into one of the user-defined custom categories (or Uncertain).

    Args:
        text: The input string to classify.
        categories: List of allowed custom categories.

    Returns:
        ClassificationResult: Validated Pydantic model with classification fields.

    Raises:
        ValueError: If input is empty, category list is invalid, or category validation fails.
    """
    if not text or not text.strip():
        raise ValueError("Input text cannot be empty.")

    clean_categories = [c.strip() for c in categories if c.strip()]
    if len(clean_categories) < 2:
        raise ValueError("At least two valid custom categories must be provided.")

    llm = _get_llm()
    prompt = build_custom_prompt(clean_categories)
    chain = prompt | llm.with_structured_output(ClassificationResult)

    raw_result = chain.invoke({"text": text.strip()})

    result = ClassificationResult(**raw_result) if isinstance(raw_result, dict) else raw_result
    result.validate_category_in_allowed(clean_categories)
    return result
