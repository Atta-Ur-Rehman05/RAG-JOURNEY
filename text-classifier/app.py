import streamlit as st
from pydantic import ValidationError

from schemas import STANDARD_CATEGORIES
from classifier import classify_text, classify_text_custom

# Page configuration
st.set_page_config(
    page_title="AI Text Classifier",
    page_icon="📝",
    layout="centered"
)

# Header Section
st.title("📝 AI Text Classifier")
st.markdown("Classify text into standard or custom categories using **Google Gemini** and **LangChain**.")

# Initialize session state for widgets
if "input_text" not in st.session_state:
    st.session_state["input_text"] = ""
if "custom_categories" not in st.session_state:
    st.session_state["custom_categories"] = ""
if "classification_result" not in st.session_state:
    st.session_state["classification_result"] = None

# Input Section
st.subheader("1. Configuration & Input")

mode = st.radio(
    "Classification Mode",
    ["Standard", "Custom"],
    horizontal=True,
    help="Choose Standard for predefined sentiment/intent categories, or Custom for domain-specific categories."
)

categories: list[str] = []

if mode == "Custom":
    custom_input = st.text_area(
        "Enter custom categories (comma-separated):",
        key="custom_categories",
        placeholder="Technology, Business, Education, Healthcare, Sports",
        height=68,
        help="Provide at least two distinct categories."
    )
    categories = [c.strip() for c in custom_input.split(",") if c.strip()]
    if categories:
        st.caption(f"Defined categories: {', '.join(categories)}")

text_input = st.text_area(
    "Input Text",
    key="input_text",
    placeholder="Paste or type the text you want to classify...",
    height=150,
)

char_count = len(text_input)
st.caption(f"Character count: {char_count}")

col_btn1, col_btn2 = st.columns([1, 1])

with col_btn1:
    classify_clicked = st.button("🚀 Classify", type="primary", use_container_width=True)

with col_btn2:
    reset_clicked = st.button("🔄 Reset", use_container_width=True)

if reset_clicked:
    st.session_state["input_text"] = ""
    st.session_state["custom_categories"] = ""
    st.session_state["classification_result"] = None
    st.rerun()

# Execution & Results Section
if classify_clicked:
    clean_text = text_input.strip()
    if not clean_text:
        st.error("Please enter some text before classifying.")
    elif mode == "Custom" and len(categories) < 2:
        st.error("Please provide at least two valid custom categories (comma-separated).")
    else:
        try:
            with st.spinner("Analyzing text with Gemini..."):
                if mode == "Standard":
                    result = classify_text(clean_text)
                else:
                    result = classify_text_custom(clean_text, categories)

            st.session_state["classification_result"] = result

        except ValueError as e:
            st.error(f"Validation Error: {e}")
        except ValidationError as e:
            st.error(f"Structured response validation failed: {e.errors()[0]['msg'] if e.errors() else str(e)}")
        except Exception as e:
            err_str = str(e).lower()
            if "api key" in err_str or "invalid_grant" in err_str or "permission_denied" in err_str:
                st.error("Authentication failed. Please verify your GEMINI_API_KEY in the .env file.")
            elif "rate limit" in err_str or "resource_exhausted" in err_str or "429" in err_str:
                st.warning("Rate limit reached. Please wait a few moments before trying again.")
            elif "connection" in err_str or "network" in err_str or "timeout" in err_str or "getaddrinfo" in err_str:
                st.error("Network connection error. Please check your internet connection and try again.")
            else:
                st.error(f"An unexpected error occurred: {type(e).__name__} - {e}")

# Display Results if present
result = st.session_state.get("classification_result")
if result:
    st.divider()
    st.success("Text successfully classified!")
    st.subheader("Classification Results")

    col_cat, col_conf = st.columns([1, 1])

    category_emoji_map = {
        "Positive": "✅",
        "Negative": "❌",
        "Neutral": "➖",
        "Question": "❓",
        "Complaint": "⚠️",
        "Uncertain": "🤷",
    }
    emoji = category_emoji_map.get(result.category, "🏷️")

    with col_cat:
        st.metric(label="Predicted Category", value=f"{emoji} {result.category}")

    with col_conf:
        st.metric(label="Estimated Confidence", value=f"{result.confidence:.1f}%")

    st.info(f"**Explanation:**\n{result.explanation}")

    with st.expander("📌 Key Indicators", expanded=True):
        if result.key_indicators:
            for indicator in result.key_indicators:
                st.markdown(f"- {indicator}")
        else:
            st.caption("No specific key indicators extracted.")

# Informational Footer Sections
st.divider()

with st.expander("ℹ️ How Classification Works"):
    st.markdown("""
This application uses **Google Gemini** via **LangChain** to analyze text and assign it to a category.

1. **Prompt Template:** Your input is wrapped in a structured prompt template defining the categories, constraints, and instructions.
2. **LangChain LCEL Chain:** The prompt is piped to the Gemini model initialized with `with_structured_output(ClassificationResult)`.
3. **Pydantic Validation:** The model's JSON response is automatically parsed and validated against the Pydantic schema.
4. **Structured Presentation:** The result includes the predicted category, model-estimated confidence, explanation, and key textual indicators.
""")

with st.expander("📋 Supported Categories"):
    st.markdown("**Standard Predefined Categories:**")
    for cat in STANDARD_CATEGORIES:
        st.markdown(f"- `{cat}`")
    st.markdown("\n**Custom Mode:** Define your own domain-specific categories separated by commas.")

with st.expander("🛠️ About This Project"):
    st.markdown("""
- **Frameworks:** Python · Streamlit · LangChain · Google GenAI SDK · Pydantic · UV
- **Purpose:** Demonstrate practical LLM integration, prompt engineering, and structured output parsing.
- **Note on Confidence:** The confidence score represents the model's self-estimated certainty, not a mathematically calibrated probability.
""")
