from pydantic import BaseModel, Field


class DocumentPage(BaseModel):
    page_number: int = Field(ge=1)
    text: str


class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    page_number: int = Field(ge=1)
    chunk_index: int = Field(ge=0)
    text: str = Field(min_length=1)


class DocumentRecord(BaseModel):
    document_id: str
    filename: str
    content_type: str
    size_bytes: int = Field(ge=0)
    sha256: str
    page_count: int = Field(ge=1)
    chunk_count: int = Field(ge=1)
    created_at: str


class RetrievalHit(BaseModel):
    chunk: DocumentChunk
    score: float
    retrieval_method: str
    rank: int = Field(ge=1)


class DocumentUploadResponse(BaseModel):
    success: bool = True
    duplicate: bool = False
    document: DocumentRecord