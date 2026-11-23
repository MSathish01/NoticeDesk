import json
import math
import re
from pathlib import Path
from typing import List, Dict, Any

COMMON_GST_STOPWORDS = {"notice", "return", "returns", "tax", "gst", "cgst", "form", "under", "for", "and", "in", "to", "of", "the", "a", "is", "received", "issued"}


def tokenize(text: str) -> List[str]:
    # Normalize punctuation, keep hyphens inside identifiers like drc-01b, asmt-10
    clean = re.sub(r'[^a-zA-Z0-9_\-]', ' ', text.lower())
    return [w for w in clean.split() if w]


class LocalKnowledgeBase:
    def __init__(self, data_path: str = None):
        if data_path is None:
            data_path = str(Path(__file__).parent.parent / "data" / "sources.json")
        self.data_path = data_path
        self.documents: List[Dict[str, Any]] = []
        self.doc_freq: Dict[str, int] = {}
        self.load_documents()

    def load_documents(self):
        with open(self.data_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        # Compute document frequencies for true IDF
        self.doc_freq = {}
        for doc in self.documents:
            text = f"{doc.get('form', '')} {doc.get('section', '')} {doc.get('title', '')} {doc.get('summary', '')}"
            unique_tokens = set(tokenize(text))
            for t in unique_tokens:
                self.doc_freq[t] = self.doc_freq.get(t, 0) + 1

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Lightweight BM25 / TF-IDF ranker with boosting for form names and section numbers.
        Downweights common legal boilerplate stopwords.
        """
        query_tokens = tokenize(query)
        if not query_tokens:
            return self.documents[:top_k]

        total_docs = len(self.documents)
        scored_docs = []

        for doc in self.documents:
            form_tokens = set(tokenize(doc.get("form", "")))
            section_tokens = set(tokenize(doc.get("section", "")))
            title_tokens = tokenize(doc.get("title", ""))
            summary_tokens = tokenize(doc.get("summary", ""))

            all_tokens = tokenize(f"{doc.get('form', '')} {doc.get('section', '')} {doc.get('title', '')} {doc.get('summary', '')}")
            doc_len = len(all_tokens) + 1

            score = 0.0
            for token in query_tokens:
                # Calculate Inverse Document Frequency (IDF)
                df = self.doc_freq.get(token, 1)
                idf = math.log((total_docs + 1) / (df + 0.5)) + 1.0

                # Downweight generic GST stopwords
                if token in COMMON_GST_STOPWORDS:
                    idf *= 0.1

                # Exact match in form name (e.g. drc-01b, asmt-10, gstr-3a) gets massive boost
                if token in form_tokens:
                    score += 15.0 * idf

                # Match in section or rule gets strong boost
                if token in section_tokens:
                    score += 8.0 * idf

                # Frequency in body
                tf = all_tokens.count(token) / doc_len
                score += tf * idf * 2.0

            scored_docs.append((score, doc))

        scored_docs.sort(key=lambda x: x[0], reverse=True)
        return [doc for score, doc in scored_docs[:top_k]]
