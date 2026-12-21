import requests
import streamlit as st
import fitz  # PyMuPDF
import re
from collections import Counter

OLLAMA_URL = "http://localhost:11434/api/generate"
DEFAULT_MODEL = "llama3.2:3b"

st.set_page_config(page_title="Notes-Based Study Coach", page_icon="📚", layout="centered")
st.title("📚 Notes-Based Study Coach")
st.caption("Ask questions about your own PDF notes. Answers are grounded in the files you upload.")

with st.sidebar:
    st.header("Settings")
    model = st.text_input("Ollama model", value=DEFAULT_MODEL)
    st.caption("Start Ollama and download the model before asking a question.")
    st.code("ollama pull llama3.2:3b\nollama serve", language="bash")
    st.info("Your PDFs are processed locally by this app. Only extracted text is sent to your local Ollama model.")

def extract_pdf(uploaded_file):
    pages = []
    doc = fitz.open(stream=uploaded_file.getvalue(), filetype="pdf")
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append({
                "filename": uploaded_file.name,
                "page": page_num,
                "text": re.sub(r"\s+", " ", text)
            })
    return pages

def tokens(text):
    return set(re.findall(r"[a-zA-Z0-9]{2,}", text.lower()))

def retrieve(question, pages, limit=5):
    q_tokens = tokens(question)
    scored = []
    for page in pages:
        p_tokens = tokens(page["text"])
        overlap = len(q_tokens & p_tokens)
        if overlap:
            # Simple transparent keyword matching for this MVP.
            score = overlap / max(1, len(q_tokens))
            scored.append((score, page))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [page for score, page in scored[:limit] if score > 0]

def ask_ollama(question, context_pages, model):
    context = "\n\n".join(
        f"[Source: {p['filename']}, page {p['page']}]\n{p['text'][:3500]}"
        for p in context_pages
    )
    prompt = f"""You are a careful study coach. Answer the student's question using ONLY the source excerpts below.
Use simple student-friendly language. If the excerpts do not contain enough information, say that clearly.
Do not invent facts, page numbers, quotations, or syllabus requirements.
Cite supporting material inline using [filename, page N].
If asked for an exam answer, use a definition, explanation, key points, and an example only when supported.

SOURCE EXCERPTS:
{context}

STUDENT QUESTION:
{question}

ANSWER:"""
    response = requests.post(
        OLLAMA_URL,
        json={"model": model, "prompt": prompt, "stream": False},
        timeout=180
    )
    response.raise_for_status()
    return response.json().get("response", "").strip()

if "pages" not in st.session_state:
    st.session_state.pages = []
if "history" not in st.session_state:
    st.session_state.history = []

uploads = st.file_uploader("Upload searchable PDF notes", type=["pdf"], accept_multiple_files=True)
if uploads:
    if st.button("Read uploaded notes", type="primary"):
        extracted = []
        unreadable = []
        with st.spinner("Reading PDF files..."):
            for file in uploads:
                file_pages = extract_pdf(file)
                if file_pages:
                    extracted.extend(file_pages)
                else:
                    unreadable.append(file.name)
        st.session_state.pages = extracted
        st.session_state.history = []
        st.success(f"Loaded {len(extracted)} text page(s) from {len(uploads) - len(unreadable)} PDF file(s).")
        if unreadable:
            st.warning("No selectable text found in: " + ", ".join(unreadable) + ". These may be scanned PDFs; OCR is not included in this MVP.")

if st.session_state.pages:
    names = sorted({p["filename"] for p in st.session_state.pages})
    st.caption(f"Connected study files: {', '.join(names)} · {len(st.session_state.pages)} readable page(s)")
    question = st.text_area("What do you want to understand?", placeholder="Explain the main concept in my notes...", height=90)
    if st.button("Ask my study coach", type="primary", disabled=not question.strip()):
        matches = retrieve(question, st.session_state.pages)
        if not matches:
            st.warning("I could not find relevant text in the uploaded notes. Try using the topic's exact terms, or upload the correct notes.")
        else:
            try:
                with st.spinner("Finding relevant pages and generating an answer with Ollama..."):
                    answer = ask_ollama(question.strip(), matches, model.strip())
                st.session_state.history.append({
                    "question": question.strip(),
                    "answer": answer,
                    "sources": [f"{p['filename']} — page {p['page']}" for p in matches]
                })
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to Ollama. Open Terminal and run: ollama serve")
            except requests.exceptions.HTTPError as e:
                st.error(f"Ollama returned an error: {e}. Check that the model is installed with: ollama pull {model}")
            except Exception as e:
                st.error(f"Something went wrong: {e}")

    for item in reversed(st.session_state.history):
        st.markdown("---")
        st.markdown("**Your question**")
        st.write(item["question"])
        st.markdown("**Study coach answer**")
        st.write(item["answer"])
        st.markdown("**Pages used**")
        for source in item["sources"]:
            st.write(f"- {source}")
else:
    st.info("Upload one or more PDF files, then click 'Read uploaded notes' to connect your study material.")
