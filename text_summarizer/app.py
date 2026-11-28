"""Streamlit interface for the AI Text Summarizer."""

import streamlit as st

from prompts import LENGTH_INSTRUCTIONS, STYLE_INSTRUCTIONS
from summarizer import SummarizationError, summarize_text

st.set_page_config(page_title="AI Text Summarizer", page_icon=":material/summarize:")

st.title("AI Text Summarizer", icon=":material/summarize:")
st.caption(
    "Turn long text into a clear summary. Choose a style and length to get started."
)

text = st.text_area(
    "Text to summarize",
    height=260,
    placeholder="Paste or type the text you want to summarize...",
)

style = st.segmented_control(
    "Summarization style",
    options=list(STYLE_INSTRUCTIONS),
    default="Paragraph",
)

length = st.segmented_control(
    "Summary length",
    options=list(LENGTH_INSTRUCTIONS),
    default="Medium",
)

if st.button("Summarize", type="primary", icon=":material/auto_awesome:"):
    if not text.strip():
        st.session_state.pop("summary", None)
        st.error("Please enter some text before requesting a summary.")
    elif style is None or length is None:
        st.error("Choose a summarization style and summary length.")
    else:
        try:
            with st.spinner("Generating your summary..."):
                st.session_state.summary = summarize_text(text, style, length)
        except (SummarizationError, ValueError) as error:
            st.session_state.pop("summary", None)
            st.error(str(error))

if summary := st.session_state.get("summary"):
    st.header("Your summary")
    st.markdown(summary)
    st.download_button(
        "Download summary",
        data=summary,
        file_name="summary.txt",
        mime="text/plain",
        icon=":material/download:",
    )