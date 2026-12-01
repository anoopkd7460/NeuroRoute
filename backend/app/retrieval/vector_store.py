from pathlib import Path
from threading import RLock

import chromadb

from app.core.config import get_settings
from app.retrieval.schemas import (
    DocumentChunk,
    RetrievalHit
)


class VectorStore:

    def __init__(
        self,
        directory: str | Path | None = None,
        collection=None,
        embedding_function=None
    ):

        self.lock = RLock()

        if collection is not None:
            self.collection = collection
            return

        path = Path(
            directory
            if directory is not None
            else get_settings().resolved_chroma_directory
        )

        path.mkdir(
            parents=True,
            exist_ok=True
        )

        self.client = chromadb.PersistentClient(
            path=str(path)
        )

        options = {
            "name": "neuroroute_documents"
        }

        if embedding_function is not None:
            options["embedding_function"] = (
                embedding_function
            )

        self.collection = (
            self.client.get_or_create_collection(
                **options
            )
        )

    def index_chunks(
        self,
        chunks: list[DocumentChunk]
    ):

        if not chunks:
            return

        with self.lock:

            for start in range(
                0,
                len(chunks),
                64
            ):

                batch = chunks[start:start + 64]

                self.collection.upsert(
                    ids=[
                        chunk.chunk_id
                        for chunk in batch
                    ],

                    documents=[
                        chunk.text
                        for chunk in batch
                    ],

                    metadatas=[
                        {
                            "document_id": chunk.document_id,
                            "filename": chunk.filename,
                            "page_number": chunk.page_number,
                            "chunk_index": chunk.chunk_index
                        }
                        for chunk in batch
                    ]
                )

    def delete_document(
        self,
        document_id: str
    ):

        with self.lock:
            self.collection.delete(
                where={
                    "document_id": document_id
                }
            )

    def search(
        self,
        query: str,
        document_ids: list[str],
        top_k: int = 5
    ) -> list[RetrievalHit]:

        if not document_ids or top_k <= 0:
            return []

        where = {
            "document_id": {
                "$in": list(
                    dict.fromkeys(document_ids)
                )
            }
        }

        with self.lock:

            available = self.collection.get(
                where=where,
                include=[]
            )

            count = len(
                available["ids"]
            )

            if count == 0:
                return []

            result = self.collection.query(
                query_texts=[query],

                n_results=min(
                    top_k,
                    count
                ),

                where=where,

                include=[
                    "documents",
                    "metadatas",
                    "distances"
                ]
            )

        hits = []

        for index, (
            chunk_id,
            text,
            metadata,
            distance
        ) in enumerate(
            zip(
                result["ids"][0],
                result["documents"][0],
                result["metadatas"][0],
                result["distances"][0]
            ),
            start=1
        ):

            chunk = DocumentChunk(
                chunk_id=chunk_id,
                document_id=metadata["document_id"],
                filename=metadata["filename"],
                page_number=metadata["page_number"],
                chunk_index=metadata["chunk_index"],
                text=text
            )

            hits.append(
                RetrievalHit(
                    chunk=chunk,
                    score=1 / (
                        1 + max(
                            0.0,
                            float(distance)
                        )
                    ),
                    retrieval_method="VECTOR",
                    rank=index
                )
            )

        return hits