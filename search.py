"""Find the note pages that best match a question (TF-IDF, plain Python)."""
import math
import re
from collections import Counter

from pypdf import PdfReader

STOP_WORDS = set("a an and are as at be by can define describe do does explain for from how "
                 "in is it of on or that the this to was what when where which who why with much many i my me you did do have has tell show give".split())


def stem(word):
    """Very light stemming so earned, earning and earnings all match."""
    for ending in ("ings", "ing", "ed", "s"):
        if word.endswith(ending) and len(word) - len(ending) >= 3:
            return word[:-len(ending)]
    return word


def best_lines(question, text, top=3):
    """The lines of a page that share the most words with the question."""
    wanted = set(tokens(question))
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    scored = [(len(wanted & set(tokens(line))), i) for i, line in enumerate(lines)]
    picked = sorted((s for s in scored if s[0]), key=lambda s: (-s[0], s[1]))[:top]
    return [lines[i] for _, i in sorted(picked, key=lambda s: s[1])]


def split_text(text, size=120, overlap=30):
    words = text.split()
    return [" ".join(words[i:i + size]) for i in range(0, len(words), size - overlap)]


def read_pdf(file, name):
    chunks = []
    for number, page in enumerate(PdfReader(file).pages, start=1):
        page_text = page.extract_text() or ""
        for text in split_text(page_text):
            chunks.append({"file": name, "page": number, "text": text, "page_text": page_text})
    return chunks


def tokens(text):
    return [stem(w) for w in re.findall(r"\w\w+", text.lower()) if w not in STOP_WORDS]


def search(question, chunks, top=3, min_score=0.1):
    docs = [Counter(tokens(c["text"])) for c in chunks]
    seen = Counter(word for doc in docs for word in doc)

    def vector(counts):
        weights = {w: n * (math.log((1 + len(docs)) / (1 + seen[w])) + 1)
                   for w, n in counts.items()}
        length = math.sqrt(sum(v * v for v in weights.values())) or 1
        return {w: v / length for w, v in weights.items()}

    # Ignore question words that never appear in the notes
    query = vector(Counter(w for w in tokens(question) if w in seen))
    scored = []
    for chunk, doc in zip(chunks, docs):
        weights = vector(doc)
        score = sum(value * weights.get(word, 0) for word, value in query.items())
        if score >= min_score:
            scored.append((chunk, score))
    return sorted(scored, key=lambda item: item[1], reverse=True)[:top]
