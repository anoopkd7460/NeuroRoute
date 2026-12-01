from app.core.config import get_settings
from app.retrieval.schemas import (
    DocumentChunk,
    DocumentPage
)


class TextChunker:

    def __init__(
        self,
        chunk_size: int | None = None,
        overlap: int | None = None
    ):

        settings = get_settings()

        self.chunk_size = (
            settings.CHUNK_SIZE
            if chunk_size is None
            else chunk_size
        )

        self.overlap = (
            settings.CHUNK_OVERLAP
            if overlap is None
            else overlap
        )

        if self.chunk_size <= 0:
            raise ValueError(
                "Chunk size must be positive"
            )

        if not 0 <= self.overlap < self.chunk_size:
            raise ValueError(
                "Invalid chunk overlap"
            )

    def split_text(
        self,
        text: str
    ) -> list[str]:

        text = " ".join(text.split())

        if not text:
            return []

        chunks = []
        start = 0

        while start < len(text):

            end = min(
                start + self.chunk_size,
                len(text)
            )

            chunk = text[start:end].strip()

            if chunk:
                chunks.append(chunk)

            if end == len(text):
                break

            start = end - self.overlap

        return chunks

    def chunk_document(
        self,
        document_id: str,
        filename: str,
        pages: list[DocumentPage]
    ) -> list[DocumentChunk]:

        chunks = []

        for page in pages:

            for text in self.split_text(
                page.text
            ):

                index = len(chunks)

                chunks.append(
                    DocumentChunk(
                        chunk_id=(
                            f"{document_id}:{index}"
                        ),
                        document_id=document_id,
                        filename=filename,
                        page_number=page.page_number,
                        chunk_index=index,
                        text=text
                    )
                )

        return chunks