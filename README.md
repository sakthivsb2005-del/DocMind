# DocMind: Ask Questions About Your College Notes
Upload PDF notes and ask a question. DocMind shows the best matching passages with their page numbers, or says it found nothing.

## Run
    pip install -r requirements.txt
    streamlit run app.py

## Limitations
Passage search matches words rather than meaning. Written answers need GEMINI_API_KEY in Streamlit secrets. Scanned pages are not supported.

## AI disclosure
The first version of this code was written with Claude.
