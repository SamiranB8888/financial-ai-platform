from pydantic import BaseModel


class DocumentUploadResponse(BaseModel):
    message: str
    current_assets: float
    current_liabilities: float
    net_assets_beginning: float
    net_assets_end: float
    change_in_net_assets: float
    extraordinary_loss: float
