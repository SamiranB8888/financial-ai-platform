from enum import Enum


class FinancialMetric(str, Enum):
    CURRENT_RATIO = "current_ratio"
    NET_ASSET_CHANGE = "net_asset_change"
    PERCENTAGE_CHANGE = "percentage_change"
    EXTRAORDINARY_LOSS = "extraordinary_loss"
    