# AI Text Summarizer — Architecture & Flow Diagrams

This document describes the module architecture and runtime execution flow of the AI Text Summarizer application.

## 1. System Architecture

```mermaid
flowchart LR
    User["User (Browser)"] --> App["app.py (Streamlit UI)"]
    App -->|"STYLE_INSTRUCTIONS & LENGTH_INSTRUCTIONS"| Prompts["prompts.py (Prompt Builder)"]
    App -->|"summarize_text(text, style, length)"| Summarizer["summarizer.py (LLM Orchestrator)"]
    Summarizer -->|"create_summary_prompt(style, length)"| Prompts
    Env[".env (GEMINI_API_KEY, GEMINI_MODEL)"] -->|"load_dotenv()"| Summarizer
    Summarizer -->|"init_chat_model & invoke()"| LangChain["LangChain Google GenAI"]
    LangChain -->|"HTTPS API Request"| Gemini["Google Gemini API"]
    Main["main.py (Standalone Test Script)"] -->|"init_chat_model('google_genai:gemini-3.5-flash')"| LangChain
```

### Module Responsibilities

| File | Responsibility |
| --- | --- |
| `app.py` | Renders the Streamlit UI (`text_area`, `segmented_control` for style and length, `Summarize` button, `st.session_state.summary`, and `.txt` download). |
| `prompts.py` | Defines `STYLE_INSTRUCTIONS` and `LENGTH_INSTRUCTIONS`, validates options, and builds the `ChatPromptTemplate` in `create_summary_prompt()`. |
| `summarizer.py` | Loads `.env` credentials, selects primary and fallback Gemini models, invokes LangChain, handles transient/API errors, and extracts plain text from string or content-block responses. |
| `.env` | Stores `GEMINI_API_KEY` and optional `GEMINI_MODEL` override. |
| `main.py` | Minimal standalone script for quick direct model testing. |

---

## 2. End-to-End Request & Error-Handling Flow

```mermaid
flowchart TD
    Start(["User clicks Summarize in app.py"]) --> UiCheck{"Input text non-empty and style/length selected?"}
    UiCheck -->|"No"| UiErr["Show st.error() in UI"]
    UiCheck -->|"Yes"| CallSum["Call summarize_text(text, style, length)"]

    CallSum --> KeyCheck{"GEMINI_API_KEY present and not placeholder?"}
    KeyCheck -->|"No"| KeyErr["Raise SummarizationError (missing API key)"]
    KeyCheck -->|"Yes"| BuildPrompt["Build messages via create_summary_prompt(style, length)"]

    BuildPrompt --> ModelList["Build candidate_models (GEMINI_MODEL or DEFAULT_MODEL + FALLBACK_MODELS)"]
    ModelList --> TryModel["Invoke candidate model via init_chat_model()"]

    TryModel -->|"Success"| ExtractText["_extract_response_text(response.content) (handles str and list of text blocks)"]
    TryModel -->|"Exception"| TransientCheck{"_is_transient_capacity_error? (503 / 429 / high demand)"}

    TransientCheck -->|"Yes & more candidates left"| TryModel
    TransientCheck -->|"No or no candidates left"| FormatErr["Raise SummarizationError via _format_api_error()"]

    ExtractText --> EmptyCheck{"Extracted summary non-empty?"}
    EmptyCheck -->|"No"| EmptyErr["Raise SummarizationError (empty or unsupported response)"]
    EmptyCheck -->|"Yes"| ReturnSummary["Save in st.session_state.summary; render markdown + Download button"]

    KeyErr --> UiCatch["app.py catches SummarizationError / ValueError and displays st.error()"]
    FormatErr --> UiCatch
    EmptyErr --> UiCatch
```

---

## 3. Sequence Flow

```mermaid
sequenceDiagram
    actor U as User
    participant A as app.py (Streamlit)
    participant S as summarizer.py
    participant P as prompts.py
    participant G as Google Gemini API

    U->>A: Enter text, choose style & length, click Summarize
    A->>S: summarize_text(text, style, length)
    S->>S: Load .env & validate GEMINI_API_KEY
    S->>P: create_summary_prompt(style, length)
    P-->>S: ChatPromptTemplate messages
    loop For each candidate model in candidate_models
        S->>G: model.invoke(messages)
        alt Model succeeds
            G-->>S: AIMessage (str or content-block list)
        else Transient 503 / 429 error
            G-->>S: Error (try next fallback model)
        else Auth / 404 / other error
            G-->>S: Error (raise SummarizationError immediately)
        end
    end
    S->>S: _extract_response_text(response.content)
    S-->>A: Summary string
    A-->>U: Display summary & Download summary (.txt) button
```
