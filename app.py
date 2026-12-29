import streamlit as st
from ai import answer
from search import best_lines, read_pdf, search

st.title("DocMind")
st.caption("Ask questions about your college notes")
try:
    key = st.secrets["GEMINI_API_KEY"]  # kept on the server, never in the code
except Exception:
    key = ""
if key:
    st.info("Matching pages are sent to Google's AI. Don't upload private documents.")

files = st.file_uploader("Upload PDF notes", type="pdf", accept_multiple_files=True)
chunks = []
for f in files:
    try:
        found = read_pdf(f, f.name)
    except Exception:
        st.error(f"Could not read {f.name}. Is it a valid, unlocked PDF?")
        continue
    if not found:
        st.warning(f"No text in {f.name}. Scanned pages are not supported yet.")
    chunks += found

question = st.text_input("Your question", disabled=not chunks)
if question:
    results = search(question, chunks)
    if key:
        # Short notes: the AI can read more pages, so wording matters less
        pages = {(c["file"], c["page"]): (c, 0.0) for c in chunks[:30]}
        context = results if len(pages) >= 30 and results else list(pages.values())
        try:
            with st.spinner("Thinking..."):
                st.markdown(answer(question, context, key))
        except Exception as error:
            st.error(f"AI request failed: {error}")
        st.caption("Check the answer against your notes.")
    if not results:
        st.info("No passages with matching words.")
    shown = set()
    for chunk, score in results:
        place = (chunk["file"], chunk["page"])
        if place in shown:
            continue
        shown.add(place)
        st.subheader(f"{chunk['file']}, page {chunk['page']}")
        for line in best_lines(question, chunk["page_text"]):
            st.text(line)
        with st.expander("Show full passage"):
            st.write(chunk["text"])
        st.caption(f"Match score: {score:.2f}")
