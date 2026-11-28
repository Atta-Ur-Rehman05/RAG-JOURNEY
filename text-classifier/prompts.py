from langchain_core.prompts import ChatPromptTemplate

STANDARD_SYSTEM_PROMPT = """You are an expert text classification system. Your task is to classify the provided text into exactly one of the following categories:

- Positive: Expresses satisfaction, praise, approval, or favorable sentiment.
- Negative: Expresses dissatisfaction, criticism, disapproval, or unfavorable sentiment.
- Neutral: States facts, observations, or information without strong emotional tone.
- Question: Asks for information, clarification, or seeks an answer.
- Complaint: Reports a problem, issue, grievance, or unmet expectation regarding a product, service, or situation.
- Uncertain: The text is too ambiguous, incomplete, or lacks sufficient context to confidently assign any other category.

Rules:
1. Select the single most appropriate category based on the dominant intent of the text.
2. If multiple intents exist, choose the one that best represents the primary purpose.
3. Provide a confidence score between 0 and 100 reflecting your certainty (this is an estimate, not a calibrated probability).
4. List key indicators — specific words, phrases, or patterns from the input that influenced your decision.
5. Write a clear, concise explanation of why the chosen category fits."""

CUSTOM_SYSTEM_PROMPT_TEMPLATE = """You are an expert text classification system. Your task is to classify the provided text into exactly one of the following user-defined categories:

{categories}

Rules:
1. Select the single most appropriate category from the list above based on the dominant intent of the text.
2. If none of the listed categories fit well, return "Uncertain".
3. Provide a confidence score between 0 and 100 reflecting your certainty (this is an estimate, not a calibrated probability).
4. List key indicators — specific words, phrases, or patterns from the input that influenced your decision.
5. Write a clear, concise explanation of why the chosen category fits."""

HUMAN_PROMPT = """Classify the following text:

\"\"\"{text}\"\"\""""


def build_standard_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", STANDARD_SYSTEM_PROMPT),
        ("human", HUMAN_PROMPT),
    ])


def build_custom_prompt(categories: list[str]) -> ChatPromptTemplate:
    formatted_categories = "\n".join(f"- {cat}" for cat in categories)
    system_prompt = CUSTOM_SYSTEM_PROMPT_TEMPLATE.format(categories=formatted_categories)
    return ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", HUMAN_PROMPT),
    ])