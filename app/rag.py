from pathlib import Path

from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class ManualIndex:
    def __init__(self, folder="data/sops", size=150, overlap=30):
        self.chunks = []
        for path in sorted(Path(folder).glob("*.pdf")):
            for page_no, page in enumerate(PdfReader(path).pages, start=1):
                words = (page.extract_text() or "").split()
                for start in range(0, len(words), size - overlap):
                    text = " ".join(words[start:start + size])
                    self.chunks.append({"file": path.name, "page": page_no, "text": text})
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = None
        if self.chunks:
            self.matrix = self.vectorizer.fit_transform(c["text"] for c in self.chunks)

    def search(self, query, k=3, min_score=0.05):
        if self.matrix is None:
            return []
        scores = cosine_similarity(self.vectorizer.transform([query]), self.matrix)[0]
        best = scores.argsort()[::-1][:k]
        return [{**self.chunks[i], "score": round(float(scores[i]), 3)}
                for i in best if scores[i] >= min_score]