from dataclasses import dataclass
from typing import Optional


@dataclass
class FinancialStatement:
    revenue: Optional[float] = None
    current_assets: Optional[float] = None
    current_liabilities: Optional[float] = None

    net_assets_beginning: Optional[float] = None
    net_assets_end: Optional[float] = None

    change_in_net_assets: Optional[float] = None
    extraordinary_loss: Optional[float] = None