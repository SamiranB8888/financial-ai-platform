class FinancialData:

    def __init__(
        self,
        current_assets: float,
        current_liabilities: float,
        net_assets_beginning: float,
        net_assets_end: float,
        change_in_net_assets: float,
        extraordinary_loss: float,
    ):
        self.current_assets = current_assets
        self.current_liabilities = current_liabilities

        self.net_assets_beginning = net_assets_beginning
        self.net_assets_end = net_assets_end
        self.change_in_net_assets = change_in_net_assets
        self.extraordinary_loss = extraordinary_loss