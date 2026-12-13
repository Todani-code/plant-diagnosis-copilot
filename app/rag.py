from pathlib import Path
from uuid import uuid4

import chromadb
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


class ManualIndex:
    def __init__(self, folder="data/sops", size=150, overlap=30):
        self.chunks = []
        for path in sorted(Path(folder).glob("*.pdf")):
            for page_no, page in enumerate(PdfReader(path).pages, start=1):
                words = (page.extract_text() or "").split()
                for start in range(0, len(words), size - overlap):
                    text = " ".join(words[start:start + size])
                    self.chunks.append({"file": path.name, "page": page_no, "text": text})

        self.model = None
        self.collection = None
        if not self.chunks:
            return

        self.model = SentenceTransformer(MODEL_NAME)
        texts = [c["text"] for c in self.chunks]
        # Kept in memory and rebuilt whenever the API starts
        self.collection = chromadb.EphemeralClient().create_collection(
            name=f"sops-{uuid4().hex}",
            embedding_function=None,
            configuration={"hnsw": {"space": "cosine"}},
        )
        self.collection.add(
            ids=[str(i) for i in range(len(texts))],
            documents=texts,
            embeddings=self.model.encode(texts).tolist(),
        )

    def search(self, query, k=3, min_score=0.25):
        if self.collection is None:
            return []
        result = self.collection.query(
            query_embeddings=self.model.encode([query]).tolist(),
            n_results=min(k, len(self.chunks)),
        )
        passages = []
        for chunk_id, distance in zip(result["ids"][0], result["distances"][0]):
            score = 1 - distance  # cosine similarity
            if score >= min_score:
                passages.append({**self.chunks[int(chunk_id)], "score": round(score, 3)})
        return passages