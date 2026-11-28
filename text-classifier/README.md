# AI Text Classifier

An AI-powered text classification application built with Python, Streamlit, Google Gemini (`gemini-3.8-flash`), the Google GenAI SDK, and LangChain. The application analyzes user-provided text, categorizes it into predefined or custom categories, and returns structured results with Pydantic validation.

---

## 1. Project Overview

The **AI Text Classifier** demonstrates how to build an end-to-end LLM application using modern agentic and generative AI engineering principles:
- **Clean Architecture:** Strict separation between UI presentation, classification logic, prompt templating, and response validation.
- **Structured Outputs:** Direct schema enforcement using Pydantic and LangChain's `with_structured_output` API.
- **Dual Classification Modes:** Predefined sentiment/intent categories (Positive, Negative, Neutral, Question, Complaint, Uncertain) and arbitrary user-defined custom categories.
- **Enterprise-Ready Error Handling:** User-friendly handling of missing credentials, rate limits, network timeouts, and model schema validation failures without exposing sensitive API keys.

---

## 2. Features

- **Text Input & Character Counter:** Interactive text area with real-time character count.
- **Standard Classification:** Classifies text into one of six core categories:
  - `Positive` — Praise, approval, or favorable sentiment.
  - `Negative` — Dissatisfaction, disapproval, or unfavorable sentiment.
  - `Neutral` — Factual, informational, or objective statements.
  - `Question` — Inquiries or requests for clarification.
  - `Complaint` — Grievances, reports of issues or broken expectations.
  - `Uncertain` — Incomplete, ambiguous, or insufficient context.
- **Custom Classification:** Allows users to provide a comma-separated list of domain-specific categories (e.g. `Technology, Business, Healthcare, Sports`).
- **Structured Result Display:**
  - Category metric badge with contextual emoji.
  - Model-estimated confidence percentage score.
  - Detailed reasoning explanation.
  - Bulleted list of key textual indicators/keywords.
- **Reset Functionality:** Session state resets input areas and results with a single click.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| **Python 3.14+** | Core programming language |
| **Streamlit** | Interactive web interface |
| **Google GenAI SDK (`google-genai`)** | Modern Google Gemini API client |
| **Google Gemini (`gemini-3.8-flash`)** | Large language model for reasoning and classification |
| **LangChain (`langchain-google-genai`)** | Model abstraction, prompt templating, and LCEL chain execution |
| **Pydantic** | Schema definition and strict response validation |
| **python-dotenv** | Environment variable management |
| **uv** | Fast Python package and workspace management |

---

## 4. Project Architecture

The application follows a clean, single-turn LCEL (LangChain Expression Language) pipeline:

```
User Text Input
      │
      ▼
ChatPromptTemplate (System Rules + Category Definitions + Human Message)
      │
      ▼
init_chat_model (model="gemini-3.8-flash", model_provider="google_genai")
      │
      ▼
.with_structured_output(ClassificationResult)
      │
      ▼
Pydantic Validation (confidence scaling, category check)
      │
      ▼
Streamlit UI (Metrics, Alerts, Expanders)
```

---

## 5. Project Folder Structure

```
text-classifier/
│
├── app.py                  # Streamlit application UI & session handling
├── classifier.py           # LangChain model invocation & classification logic
├── prompts.py              # System and human prompt templates
├── config.py               # Environment configuration and API key retrieval
├── schemas.py              # Pydantic response models and field validators
├── requirements.txt         # Standard dependency export
├── .env                     # Local credentials (gitignored)
├── .env.example             # Environment variable template
├── .gitignore               # Ignored files and directories
├── pyproject.toml           # UV project and dependency configuration
├── uv.lock                  # UV dependency lockfile
└── README.md                # Project documentation
```

---

## 6. Module Responsibilities

| Module | Responsibility |
|---|---|
| [`app.py`](file:///c:/Users/ATTA%20UR%20REHMAN/Desktop/RAG_JOURNEY/text-classifier/app.py) | Frontend UI: manages widgets, session state, button events, and renders metrics and error messages. |
| [`classifier.py`](file:///c:/Users/ATTA%20UR%20REHMAN/Desktop/RAG_JOURNEY/text-classifier/classifier.py) | Business logic: sets up `ChatGoogleGenerativeAI`, builds LCEL chains, executes inference, and validates results against allowed categories. |
| [`prompts.py`](file:///c:/Users/ATTA%20UR%20REHMAN/Desktop/RAG_JOURNEY/text-classifier/prompts.py) | Prompt engineering: defines instructions, category definitions, dominant intent rules, and prompt templates. |
| [`schemas.py`](file:///c:/Users/ATTA%20UR%20REHMAN/Desktop/RAG_JOURNEY/text-classifier/schemas.py) | Data modeling: `ClassificationResult` schema with validators for 0-100 confidence scaling, category checks, and non-empty explanations. |
| [`config.py`](file:///c:/Users/ATTA%20UR%20REHMAN/Desktop/RAG_JOURNEY/text-classifier/config.py) | Configuration: loads `.env` securely and supplies `get_api_key()` and `get_model_name()`. |

---

## 7. Prerequisites

- Python 3.14 or higher
- [uv](https://docs.astral.sh/uv/) installed on your system
- A Google AI Studio API key ([Google AI Studio](https://aistudio.google.com/apikey))

---

## 8. Installation & Setup

1. Open your terminal and navigate to the project directory:
   ```powershell
   cd text-classifier
   ```

2. Synchronize dependencies using `uv`:
   ```powershell
   uv sync
   ```

3. Configure your environment credentials:
   Create a `.env` file from `.env.example`:
   ```powershell
   copy .env.example .env
   ```

   Edit `.env` and set your actual API key:
   ```env
   GEMINI_API_KEY=your_google_ai_studio_api_key_here
   GEMINI_MODEL=gemini-3.8-flash
   ```

---

## 9. Running the Application

Run the application using `uv`:
```powershell
uv run streamlit run app.py
```

The Streamlit web interface will open automatically in your browser at:
`http://localhost:8501`

---

## 10. Example Classifications

### Test Case 1: Positive
- **Input:** `"This application is incredibly useful. I love its interface."`
- **Predicted Category:** `Positive`
- **Expected Confidence:** `90% - 99%`
- **Key Indicators:** `["incredibly useful", "love its interface"]`

### Test Case 2: Negative
- **Input:** `"The service is terrible, and I am disappointed."`
- **Predicted Category:** `Negative`
- **Expected Confidence:** `90% - 99%`
- **Key Indicators:** `["service is terrible", "disappointed"]`

### Test Case 3: Complaint
- **Input:** `"I ordered my package five days ago, but it still hasn't arrived."`
- **Predicted Category:** `Complaint`
- **Expected Confidence:** `85% - 98%`
- **Key Indicators:** `["ordered package five days ago", "still hasn't arrived"]`

### Test Case 4: Question
- **Input:** `"How does artificial intelligence work?"`
- **Predicted Category:** `Question`
- **Expected Confidence:** `90% - 99%`
- **Key Indicators:** `["How does", "work?"]`

### Test Case 5: Neutral
- **Input:** `"The university is located in Islamabad."`
- **Predicted Category:** `Neutral`
- **Expected Confidence:** `85% - 98%`
- **Key Indicators:** `["located in Islamabad", "factual statement"]`

### Test Case 6: Custom Classification
- **Categories:** `Technology, Education, Business, Sports`
- **Input:** `"Python is one of the most popular programming languages."`
- **Predicted Category:** `Technology`
- **Expected Confidence:** `90% - 99%`
- **Key Indicators:** `["Python", "programming languages"]`

---

## 11. How LangChain is Used

1. **`init_chat_model()`** initializes the Gemini model (`model_provider="google_genai"`) with the configured API key and model name.
2. **`ChatPromptTemplate`** structures role separation with clean system prompt instructions and a parameterized human query (`{text}`).
3. **Structured Outputs with LCEL (`|` pipe operator):**
   ```python
   chain = prompt | llm.with_structured_output(ClassificationResult)
   result = chain.invoke({"text": text})
   ```
4. **Pydantic Validation:** Gemini's response conforms directly to the `ClassificationResult` schema, guaranteeing typed output before rendering in the UI.

---

## 12. Learning Outcomes

By reviewing and running this application, developers learn:
1. How to initialize and configure Google's Gemini models via LangChain's modern integration.
2. How to craft system prompts for multi-class classification and intent disambiguation.
3. How to guarantee typed JSON responses using Pydantic response models.
4. How to build clean, reactive Streamlit web applications with stateful widgets and metrics.
5. How to handle real-world API errors, rate limits, and network issues securely.
