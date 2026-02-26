import pandas as pd
import requests
import os
from io import StringIO
from datetime import datetime

class DataCollector:
    DATA_URL = (
        "https://archive.ics.uci.edu/ml/machine-learning-databases"
        "/adult/adult.data"
    )

    COLUMN_NAMES = [
        "age", "workclass", "fnlwgt", "education", "education_num",
        "marital_status", "occupation", "relationship", "race", "gender",
        "capital_gain", "capital_loss", "hours_per_week",
        "native_country", "income"
    ]

    def __init__(self):
        self.df              = None
        self.fetch_timestamp = None

    def fetch(self):
        print(f"[DATA COLLECTOR] Fetching fresh data from UCI Repository...")
        print(f"[DATA COLLECTOR] URL: {self.DATA_URL}")

        try:
            response = requests.get(self.DATA_URL, timeout=30)
            response.raise_for_status()

            self.df = pd.read_csv(
                StringIO(response.text),
                header=None,
                names=self.COLUMN_NAMES,
                sep=',',
                skipinitialspace=True,
                na_values=['?', ' ?', '? ']
            )

            self.fetch_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[DATA COLLECTOR] ✅ Fetched at {self.fetch_timestamp}")
            print(f"[DATA COLLECTOR] Shape: {self.df.shape[0]} rows, "
                  f"{self.df.shape[1]} columns")
            return self.df

        except requests.exceptions.RequestException as e:
            print(f"[DATA COLLECTOR] ⚠️ Network fetch failed: {e}")
            print(f"[DATA COLLECTOR] Trying local fallback...")
            return self._load_local_fallback()

    def _load_local_fallback(self):
        local_path = "adult.data"
        if os.path.exists(local_path):
            self.df = pd.read_csv(
                local_path,
                header=None,
                names=self.COLUMN_NAMES,
                sep=',',
                skipinitialspace=True,
                na_values=['?', ' ?', '? ']
            )
            print(f"[DATA COLLECTOR] ✅ Loaded from local fallback.")
            return self.df
        else:
            raise FileNotFoundError(
                "[DATA COLLECTOR] ❌ No data source available."
            )