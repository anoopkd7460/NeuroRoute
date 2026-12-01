import re

from rank_bm25 import BM25Okapi

from app.retrieval.schemas import (
    DocumentChunk,
    RetrievalHit
)


class BM25Retriever:

    @staticmethod
    def tokenize(text: str) -> list[str]:

        return re.findall(
            r"\w+",
            text.casefold()
        )

    def search(
        self,
        query: str,
        chunks: list[DocumentChunk],
        top_k: int = 5
    ) -> list[RetrievalHit]:

        if not chunks or top_k <= 0:
            return []

        query_tokens = self.tokenize(query)

        if not query_tokens:
            return []

        valid = [
            (chunk, self.tokenize(chunk.text))
            for chunk in chunks
        ]

        valid = [
            (chunk, tokens)
            for chunk, tokens in valid
            if tokens
        ]

        if not valid:
            return []

        corpus = [
            tokens
            for _, tokens in valid
        ]

        bm25 = BM25Okapi(corpus)

        scores = bm25.get_scores(
            query_tokens
        )

        query_terms = set(query_tokens)

        matching = [
            index
            for index, tokens in enumerate(
                corpus
            )
            if query_terms.intersection(tokens)
        ]

        matching.sort(
            key=lambda index: (
                -float(scores[index]),
                valid[index][0].chunk_id
            )
        )

        return [
            RetrievalHit(
                chunk=valid[index][0],
                score=float(scores[index]),
                retrieval_method="BM25",
                rank=rank
            )
            for rank, index in enumerate(
                matching[:top_k],
                start=1
            )
        ]