import pandas as pd
from config import COLUMN_NAMES, EXCLUDE_COLUMNS

class DataLoader:
    def __init__(self):
        self.df      = None
        self.profile = {}

    def clean(self, df):
        print("\n[AGENT] Cleaning dataset...")

        for col in df.select_dtypes(include='object').columns:
            df[col] = df[col].str.strip()

        df['income'] = df['income'].str.replace('.', '', regex=False)

        before = len(df)
        df.dropna(inplace=True)
        after = len(df)
        print(f"[AGENT] Removed {before - after} rows. Remaining: {after}")

        df.drop(columns=EXCLUDE_COLUMNS, inplace=True, errors='ignore')
        print(f"[AGENT] Dropped irrelevant columns: {EXCLUDE_COLUMNS}")

        self.df = df
        return self.df

    def profile_data(self):
        print("\n[AGENT] Profiling all variables...")

        for col in self.df.columns:
            dtype   = self.df[col].dtype
            nunique = self.df[col].nunique()
            missing = self.df[col].isnull().sum()

            if dtype == 'object':
                var_type = 'binary' if nunique == 2 else 'categorical'
            elif dtype in ['int64', 'float64']:
                var_type = 'binary' if nunique == 2 else 'numerical'
            else:
                var_type = 'categorical'

            self.profile[col] = {
                'type'   : var_type,
                'missing': missing,
                'nunique': nunique,
                'dtype'  : str(dtype)
            }
            print(f"   → {col}: {var_type} | unique={nunique} | missing={missing}")

        return self.profile