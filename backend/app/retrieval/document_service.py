from datetime import datetime, timezone
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from threading import RLock
from uuid import uuid4

from app.core.config import get_settings
from app.core.exceptions import (
    InvalidRequestError,
    NeuroRouteError
)

from app.retrieval.bm25_retriever import BM25Retriever
from app.retrieval.chunker import TextChunker
from app.retrieval.document_loader import DocumentLoader
from app.retrieval.document_store import DocumentStore
from app.retrieval.schemas import (
    DocumentRecord,
    DocumentUploadResponse,
    RetrievalHit
)
from app.retrieval.vector_store import VectorStore


class DocumentService:

    def __init__(
        self,
        store: DocumentStore | None = None,
        vector_store: VectorStore | None = None
    ):

        self.settings = get_settings()

        self.store = (
            store
            if store is not None
            else DocumentStore()
        )

        self.vector_store = vector_store

        self.loader = DocumentLoader()

        self.chunker = TextChunker()

        self.bm25 = BM25Retriever()

        self.lock = RLock()

    def get_vector_store(self) -> VectorStore:

        with self.lock:
            if self.vector_store is None:
                self.vector_store = VectorStore()

            return self.vector_store

    def ingest(
        self,
        filename: str,
        content: bytes
    ) -> DocumentUploadResponse:

        filename = Path(
            filename.replace("\\", "/")
        ).name

        if not filename or len(filename) > 255:
            raise InvalidRequestError(
                "Invalid document filename"
            )

        suffix = self.loader.validate(
            filename,
            content
        )

        digest = sha256(
            content
        ).hexdigest()

        with self.lock:

            existing = self.store.find_by_hash(
                digest
            )

            if existing is not None:
                return DocumentUploadResponse(
                    duplicate=True,
                    document=existing
                )

            pages = self.loader.load(
                filename,
                content
            )

            document_id = str(uuid4())

            chunks = self.chunker.chunk_document(
                document_id=document_id,
                filename=filename,
                pages=pages
            )

            if not chunks:
                raise InvalidRequestError(
                    "Document contains no usable chunks"
                )

            record = DocumentRecord(
                document_id=document_id,
                filename=filename,
                content_type=(
                    "application/pdf"
                    if suffix == ".pdf"
                    else "text/plain"
                ),
                size_bytes=len(content),
                sha256=digest,
                page_count=len(pages),
                chunk_count=len(chunks),
                created_at=datetime.now(
                    timezone.utc
                ).isoformat()
            )

            vector = None

            try:
                vector = self.get_vector_store()

                vector.index_chunks(chunks)

                self.store.save(
                    record,
                    chunks
                )

            except Exception as exc:

                if vector is not None:
                    try:
                        vector.delete_document(
                            document_id
                        )

                    except Exception:
                        pass

                raise NeuroRouteError(
                    message="Document indexing failed",
                    code="DOCUMENT_INDEXING_FAILED",
                    status_code=500
                ) from exc

            return DocumentUploadResponse(
                document=record
            )

    def search_vector(
        self,
        query: str,
        document_ids: list[str],
        top_k: int
    ) -> list[RetrievalHit]:

        self.store.get_chunks(
            document_ids
        )

        return self.get_vector_store().search(
            query=query,
            document_ids=document_ids,
            top_k=top_k
        )

    def search_keyword(
        self,
        query: str,
        document_ids: list[str],
        top_k: int
    ) -> list[RetrievalHit]:

        chunks = self.store.get_chunks(
            document_ids
        )

        return self.bm25.search(
            query=query,
            chunks=chunks,
            top_k=top_k
        )


@lru_cache(maxsize=1)
def get_document_service() -> DocumentService:
    return DocumentService()