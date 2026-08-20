from fastapi import APIRouter, Depends, File, UploadFile

from app.application.documents.ingest_document import IngestDocumentUseCase
from app.dependencies.documents import get_ingest_document_use_case
from app.schemas.documents import DocumentUploadResponse


router = APIRouter()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
)
def upload_document(
    file: UploadFile = File(...),
    use_case: IngestDocumentUseCase = Depends(
        get_ingest_document_use_case
    ),
):

    content = file.file.read()

    financial_data = use_case.execute(
        content,
        filename=file.filename,
        content_type=file.content_type,
    )

    return {
        "message": "Document uploaded successfully",
        "current_assets": financial_data.current_assets,
        "current_liabilities": financial_data.current_liabilities,
        "net_assets_beginning": financial_data.net_assets_beginning,
        "net_assets_end": financial_data.net_assets_end,
        "change_in_net_assets": financial_data.change_in_net_assets,
        "extraordinary_loss": financial_data.extraordinary_loss,
    }
