# Notes-Based Study Coach

A local-first MVP for the FlyRank capstone. Upload your own searchable PDF notes, ask a question, and receive an answer grounded in the most relevant pages.

## What it does
1. Reads text from PDFs you upload in the app.
2. Finds pages with matching keywords.
3. Sends those excerpts to a local Ollama model.
4. Displays the answer and the PDF page references used.

## Requirements
- macOS / Windows / Linux
- Python 3.10+
- Ollama installed locally
- Enough memory to run the selected Ollama model

## Setup on macOS

Open Terminal and enter these commands one by one:

```bash
cd notes_based_study_coach
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Install Ollama from https://ollama.com, then in Terminal:

```bash
ollama pull llama3.2:3b
ollama serve
```

Keep Ollama running. Open a second Terminal window, activate the project environment again, and run:

```bash
cd notes_based_study_coach
source .venv/bin/activate
streamlit run app.py
```

Streamlit opens the app in your browser (usually http://localhost:8501).

## First end-to-end test
1. Use a PDF with selectable/searchable text (not a scanned image-only PDF).
2. Upload it and click **Read uploaded notes**.
3. Ask a question whose answer is clearly present in the PDF.
4. Check that the answer includes source filename and page references.
5. Ask something absent from the notes. The agent should say the excerpts do not contain enough information, or that it could not find relevant text.

## MVP boundaries
- Keyword-overlap retrieval only; it is intentionally simple.
- PDF text extraction only; OCR is not included.
- No web search, email, calendar, cloud sync, or automatic file changes.
- The app does not write to or delete original PDFs.

## Build log
Keep this log truthful. Add an entry after each real attempt; do not claim a test passed until you have run it.

| Date/time | What I tried | What happened / error | Change made | Result |
|---|---|---|---|---|
| | Created the Python environment and installed requirements | | | |
| | Started Ollama and downloaded the model | | | |
| | Uploaded a searchable PDF and extracted its pages | | | |
| | Asked a question answered in the PDF | | | |
| | Asked a question not covered by the PDF | | | |

## Two-minute raw run capture checklist
Record your screen without editing. Show:
1. The app running.
2. Uploading a real course PDF and clicking **Read uploaded notes**.
3. Asking a question answered in the PDF.
4. The generated answer and the pages used.
5. Asking a question not covered by the notes and showing the limitation response.

Use macOS Screenshot toolbar (Shift + Command + 5) or QuickTime Player screen recording. Save the original recording and upload it with the build log and project files.
