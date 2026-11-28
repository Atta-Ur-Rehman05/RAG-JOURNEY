"""Prompt instructions for the supported summary styles and lengths."""

from langchain_core.prompts import ChatPromptTemplate

STYLE_INSTRUCTIONS = {
    "Bullet points": (
        "Extract the most important information and present it as clear bullet "
        "points. Avoid unnecessary explanations."
    ),
    "Formal": (
        "Write a professional, formal summary. Maintain the original meaning "
        "and use appropriate professional language."
    ),
    "ELI5": (
        "Explain the main ideas in very simple English. Avoid complicated "
        "terminology and make the result easy for a beginner to understand."
    ),
    "Paragraph": (
        "Write a well-structured paragraph that preserves the central ideas "
        "and avoids unnecessary repetition."
    ),
}

LENGTH_INSTRUCTIONS = {
    "Short": "Include only the most important information.",
    "Medium": "Cover the main ideas with sufficient context.",
    "Detailed": "Provide a comprehensive summary that covers the important details.",
}


def create_summary_prompt(style: str, length: str) -> ChatPromptTemplate:
    """Build a prompt for the selected style and summary length."""
    if style not in STYLE_INSTRUCTIONS:
        raise ValueError("Please choose a valid summarization style.")
    if length not in LENGTH_INSTRUCTIONS:
        raise ValueError("Please choose a valid summary length.")

    return ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a helpful assistant that summarizes user-provided text. "
                "Follow these style instructions: {style_instructions}\n"
                "Follow these length instructions: {length_instructions}",
            ),
            ("human", "Summarize the following text:\n\n{text}"),
        ]
    ).partial(
        style_instructions=STYLE_INSTRUCTIONS[style],
        length_instructions=LENGTH_INSTRUCTIONS[length],
    )
