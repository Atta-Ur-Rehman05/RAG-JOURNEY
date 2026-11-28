# AI Text Summarizer

A small Streamlit app that uses LangChain and OpenAI GPT-4o to summarize text in
four styles and three lengths.

## Features

- Bullet points, Formal, ELI5, and Paragraph styles
- Short, Medium, and Detailed summaries
- Loading feedback, clear errors, and a `.txt` download

## Technology

Python, uv, Streamlit, LangChain, `langchain-openai`, and `python-dotenv`.

## Project structure

```text
text_summarizer/
├── app.py
├── prompts.py
├── summarizer.py
├── .env
├── .gitignore
├── requirements.txt
├── pyproject.toml
├── uv.lock
└── README.md
```

`app.py` provides the interface, `prompts.py` defines the style and length
instructions, and `summarizer.py` invokes the configured chat model.

## Prerequisites

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/)
- An OpenAI API key with access to GPT-4o

## Installation

From this directory, install the project dependencies:

```powershell
uv sync
```

The required packages are also listed in `requirements.txt`. Dependency
management is handled by `pyproject.toml` and the workspace `uv.lock`.

## Configure the API key

Set these values in `.env`:

```dotenv
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o
```

Replace the placeholder with your own API key. Keep `.env` private; it is
excluded from Git.

## Run the application

```powershell
uv run streamlit run app.py
```

Paste text into the input area, choose a style and length, and select
**Summarize**. When the result appears, use **Download summary** to save it as a
text file.