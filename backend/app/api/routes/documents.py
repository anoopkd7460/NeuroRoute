from fastapi import (
    APIRouter,
    Depends,
    File,
    UploadFile
)

from app.core.exceptions import InvalidRequestError

from app.retrieval.document_loader import DocumentLoader
from app.retrieval.document_service import (
    DocumentService,
    get_document_service
)
from app.retrieval.schemas import DocumentUploadResponse


router = APIRouter(tags=["Documents"])


@router.post(
    "/documents",
    response_model=DocumentUploadResponse
)
def upload_document(
    file: UploadFile = File(...),
    service: DocumentService = Depends(
        get_document_service
    )
) -> DocumentUploadResponse:

    try:
        content = file.file.read(
            DocumentLoader.MAX_FILE_SIZE + 1
        )

        if len(content) > (
            DocumentLoader.MAX_FILE_SIZE
        ):
            raise InvalidRequestError(
                "Document exceeds the 10 MB limit"
            )

        return service.ingest(
            filename=file.filename or "",
            content=content
        )

    finally:
        file.file.close()


@router.get("/documents")
def list_documents(
    service: DocumentService = Depends(
        get_document_service
    )
):

    documents = (
        service.store.list_documents()
    )

    return {
        "success": True,
        "count": len(documents),
        "documents": documents
    }