import json
from pathlib import Path
from threading import RLock
from uuid import UUID, uuid4

from app.core.config import get_settings
from app.core.exceptions import InvalidRequestError
from app.retrieval.schemas import (
    DocumentChunk,
    DocumentRecord
)


class DocumentStore:

    def __init__(
        self,
        directory: str | Path | None = None
    ):
        self.directory = Path(
            directory
            if directory is not None
            else get_settings().resolved_document_directory
        )

        self.directory.mkdir(
            parents=True,
            exist_ok=True
        )

        self.lock = RLock()

    @staticmethod
    def validate_id(document_id: str) -> str:
        try:
            return str(UUID(document_id))

        except (ValueError, TypeError) as exc:
            raise InvalidRequestError(
                "Invalid document identifier"
            ) from exc

    def manifest_path(
        self,
        document_id: str
    ) -> Path:

        document_id = self.validate_id(
            document_id
        )

        return self.directory / (
            f"{document_id}.json"
        )

    def save(
        self,
        record: DocumentRecord,
        chunks: list[DocumentChunk]
    ):

        path = self.manifest_path(
            record.document_id
        )

        payload = {
            "document": record.model_dump(),
            "chunks": [
                chunk.model_dump()
                for chunk in chunks
            ]
        }

        temporary = self.directory / (
            f"{uuid4()}.tmp"
        )

        with self.lock:
            try:
                temporary.write_text(
                    json.dumps(
                        payload,
                        ensure_ascii=False
                    ),
                    encoding="utf-8"
                )

                temporary.replace(path)

            finally:
                temporary.unlink(
                    missing_ok=True
                )

    def read(
        self,
        document_id: str
    ) -> tuple[
        DocumentRecord,
        list[DocumentChunk]
    ]:

        path = self.manifest_path(
            document_id
        )

        with self.lock:
            if not path.exists():
                raise InvalidRequestError(
                    f"Document not found: {document_id}"
                )

            data = json.loads(
                path.read_text(
                    encoding="utf-8"
                )
            )

        record = DocumentRecord.model_validate(
            data["document"]
        )

        chunks = [
            DocumentChunk.model_validate(item)
            for item in data["chunks"]
        ]

        return record, chunks

    def list_documents(
        self
    ) -> list[DocumentRecord]:

        records = []

        with self.lock:
            for path in sorted(
                self.directory.glob("*.json")
            ):
                record, _ = self.read(
                    path.stem
                )

                records.append(record)

        return records

    def find_by_hash(
        self,
        sha256: str
    ) -> DocumentRecord | None:

        return next(
            (
                record
                for record in self.list_documents()
                if record.sha256 == sha256
            ),
            None
        )

    def get_chunks(
        self,
        document_ids: list[str]
    ) -> list[DocumentChunk]:

        if not document_ids:
            raise InvalidRequestError(
                "Document IDs are required for retrieval"
            )

        chunks = []

        for document_id in dict.fromkeys(
            document_ids
        ):
            _, document_chunks = self.read(
                document_id
            )

            chunks.extend(document_chunks)

        return chunks