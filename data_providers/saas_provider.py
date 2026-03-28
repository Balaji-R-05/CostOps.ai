from .base import BaseDataProvider
import pandas as pd
import os

class SaaSProvider(BaseDataProvider):
    def fetch_data(self) -> str:
        try:
            base_dir = os.path.dirname(os.path.dirname(__file__))
            df = pd.read_csv(os.path.join(base_dir, "data", "saas_licenses.csv"))
            return df.to_csv(index=False)
        except Exception as e:
            return f"SaaS Integration Error: {e}"
