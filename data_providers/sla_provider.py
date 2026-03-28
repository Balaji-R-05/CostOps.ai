from .base import BaseDataProvider
import pandas as pd
import os

class SLAMetricsProvider(BaseDataProvider):
    def fetch_data(self) -> str:
        try:
            base_dir = os.path.dirname(os.path.dirname(__file__))
            df = pd.read_csv(os.path.join(base_dir, "data", "sla_metrics.csv"))
            return df.to_csv(index=False)
        except Exception as e:
            return f"Datadog Integration Error: {e}"
