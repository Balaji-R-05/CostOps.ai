from .base import BaseDataProvider
import pandas as pd
import os

class AWSCostProvider(BaseDataProvider):
    def fetch_data(self) -> str:
        try:
            base_dir = os.path.dirname(os.path.dirname(__file__))
            df = pd.read_csv(os.path.join(base_dir, "data", "aws_costs.csv"))
            return df.to_csv(index=False)
        except Exception as e:
            return f"AWS Integration Error: {e}"
