from app.core.config import get_settings
from app.retrieval.schemas import (
    DocumentChunk,
    RetrievalHit
)


class HybridRetriever:

    def __init__(
        self,
        rrf_k: int | None = None
    ):

        self.rrf_k = (
            get_settings().RRF_K
            if rrf_k is None
            else rrf_k
        )

        if self.rrf_k <= 0:
            raise ValueError(
                "RRF constant must be positive"
            )

    def fuse(
        self,
        vector_hits: list[RetrievalHit],
        keyword_hits: list[RetrievalHit],
        top_k: int = 5
    ) -> list[RetrievalHit]:

        if top_k <= 0:
            return []

        scores: dict[str, float] = {}

        chunks: dict[str, DocumentChunk] = {}

        for hits in (
            vector_hits,
            keyword_hits
        ):

            seen = set()

            for rank, hit in enumerate(
                hits,
                start=1
            ):

                chunk_id = hit.chunk.chunk_id

                if chunk_id in seen:
                    continue

                seen.add(chunk_id)

                chunks[chunk_id] = hit.chunk

                scores[chunk_id] = (
                    scores.get(
                        chunk_id,
                        0.0
                    )
                    + 1 / (
                        self.rrf_k + rank
                    )
                )

        ordered = sorted(
            scores,
            key=lambda chunk_id: (
                -scores[chunk_id],
                chunk_id
            )
        )

        return [
            RetrievalHit(
                chunk=chunks[chunk_id],

                score=scores[chunk_id],

                retrieval_method="HYBRID",

                rank=rank
            )

            for rank, chunk_id in enumerate(
                ordered[:top_k],
                start=1
            )
        ]