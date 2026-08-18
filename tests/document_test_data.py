VALID_FINANCIAL_DOCUMENT = b"""\
current_assets: 120000
current_liabilities: 30000
net_assets_beginning: 100000
net_assets_end: 190000
change_in_net_assets: 90000
extraordinary_loss: -5000
revenue: 500000
"""


def expected_financial_data():
    return {
        "current_assets": 120000,
        "current_liabilities": 30000,
        "net_assets_beginning": 100000,
        "net_assets_end": 190000,
        "change_in_net_assets": 90000,
        "extraordinary_loss": -5000,
    }
