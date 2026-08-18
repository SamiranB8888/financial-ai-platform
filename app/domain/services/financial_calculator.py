class FinancialCalculator:

    def calculate_current_ratio(
        self,
        current_assets: float,
        current_liabilities: float,
    ) -> float:

        if current_liabilities == 0:
            raise ValueError(
                "Current liabilities cannot be zero."
            )

        return current_assets / current_liabilities

    def calculate_net_asset_change(
        self,
        net_assets_beginning: float,
        net_assets_end: float,
    ) -> float:

        return net_assets_end - net_assets_beginning

    def calculate_percentage_change(
        self,
        beginning_value: float,
        ending_value: float,
    ) -> float:

        if beginning_value == 0:
            raise ValueError(
                "Beginning value cannot be zero."
            )

        return (
            (ending_value - beginning_value)
            / beginning_value
        ) * 100

    def get_extraordinary_loss(
        self,
        extraordinary_loss: float,
    ) -> float:

        return extraordinary_loss