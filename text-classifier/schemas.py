from pydantic import BaseModel, Field, field_validator


STANDARD_CATEGORIES = [
    "Positive",
    "Negative",
    "Neutral",
    "Question",
    "Complaint",
    "Uncertain",
]


class ClassificationResult(BaseModel):
    """
    Pydantic schema representing the structured output from the Gemini classification model.
    """
    category: str = Field(
        description="The predicted classification category from the allowed set."
    )
    confidence: float = Field(
        ge=0.0,
        le=100.0,
        description="Model-estimated confidence score between 0 and 100 (not a calibrated probability)."
    )
    explanation: str = Field(
        min_length=1,
        description="Clear and concise explanation justifying the chosen classification."
    )
    key_indicators: list[str] = Field(
        default_factory=list,
        description="Key words, phrases, or textual patterns that influenced the classification."
    )

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Category must not be empty.")
        return v.strip()

    @field_validator("confidence", mode="before")
    @classmethod
    def scale_confidence(cls, v: float | int) -> float:
        """
        Ensures confidence is represented on a 0-100 scale.
        If the model provides a decimal ratio between 0 and 1 (e.g., 0.95), convert it to 95.0.
        """
        val = float(v)
        if 0.0 < val <= 1.0:
            val = val * 100.0
        return round(val, 2)

    @field_validator("explanation")
    @classmethod
    def validate_explanation(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Explanation must not be empty.")
        return v.strip()

    def validate_category_in_allowed(self, allowed_categories: list[str]) -> None:
        """
        Validates that the predicted category strictly matches one of the allowed categories.
        Allows case-insensitive matching and maps to the official category name.
        """
        allowed_map = {cat.lower(): cat for cat in allowed_categories}
        allowed_map["uncertain"] = "Uncertain"

        if self.category.lower() in allowed_map:
            self.category = allowed_map[self.category.lower()]
        else:
            raise ValueError(
                f"Predicted category '{self.category}' does not match any allowed category: {allowed_categories}"
            )
