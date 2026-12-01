from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.core.exceptions import InvalidRequestError
from app.retrieval.schemas import DocumentPage


class DocumentLoader:
    MAX_FILE_SIZE = 10 * 1024 * 1024
    MAX_PAGES = 200
    MAX_TEXT_LENGTH = 500_000

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".txt"
    }

    def validate(
        self,
        filename: str,
        content: bytes
    ) -> str:

        suffix = Path(filename).suffix.lower()

        if suffix not in self.SUPPORTED_EXTENSIONS:
            raise InvalidRequestError(
                "Only PDF and TXT documents are supported"
            )

        if not content:
            raise InvalidRequestError(
                "Document is empty"
            )

        if len(content) > self.MAX_FILE_SIZE:
            raise InvalidRequestError(
                "Document exceeds the 10 MB limit"
            )

        if (
            suffix == ".pdf"
            and not content.startswith(b"%PDF-")
        ):
            raise InvalidRequestError(
                "Invalid PDF file signature"
            )

        return suffix

    def load(
        self,
        filename: str,
        content: bytes
    ) -> list[DocumentPage]:

        suffix = self.validate(
            filename,
            content
        )

        if suffix == ".txt":
            pages = self.load_text(content)
        else:
            pages = self.load_pdf(content)

        total_length = sum(
            len(page.text)
            for page in pages
        )

        if total_length > self.MAX_TEXT_LENGTH:
            raise InvalidRequestError(
                "Extracted document text exceeds limit"
            )

        if not any(
            page.text.strip()
            for page in pages
        ):
            raise InvalidRequestError(
                "No extractable document text found"
            )

        return pages

    def load_text(
        self,
        content: bytes
    ) -> list[DocumentPage]:

        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise InvalidRequestError(
                "TXT files must use UTF-8 encoding"
            ) from exc

        if "\x00" in text:
            raise InvalidRequestError(
                "Invalid text document"
            )

        return [
            DocumentPage(
                page_number=1,
                text=text.strip()
            )
        ]

    def load_pdf(
        self,
        content: bytes
    ) -> list[DocumentPage]:

        try:
            reader = PdfReader(
                BytesIO(content)
            )

            if reader.is_encrypted:
                raise InvalidRequestError(
                    "Encrypted PDFs are not supported"
                )

            if len(reader.pages) > self.MAX_PAGES:
                raise InvalidRequestError(
                    "PDF exceeds the 200-page limit"
                )

            pages = []

            for index, page in enumerate(
                reader.pages,
                start=1
            ):
                pages.append(
                    DocumentPage(
                        page_number=index,
                        text=(
                            page.extract_text()
                            or ""
                        ).strip()
                    )
                )

            return pages

        except InvalidRequestError:
            raise

        except Exception as exc:
            raise InvalidRequestError(
                "Unable to extract PDF text"
            ) from exc