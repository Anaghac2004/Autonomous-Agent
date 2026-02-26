import pandas as pd
import numpy as np
from sklearn.feature_selection import mutual_info_classif
from sklearn.preprocessing import LabelEncoder
from config import TARGET_COLUMN, REDUNDANCY_THRESHOLD

class HypothesisGenerator:
    def __init__(self, profile, df):
        self.profile = profile
        self.target  = TARGET_COLUMN
        self.df      = df

    def compute_priority_scores(self):
        print("\n[AGENT] Computing Mutual Information scores...")
        df_encoded = self.df.copy()

        for col in df_encoded.select_dtypes(include='object').columns:
            le = LabelEncoder()
            df_encoded[col] = le.fit_transform(df_encoded[col].astype(str))

        X = df_encoded.drop(columns=[self.target])
        y = df_encoded[self.target]

        try:
            mi_scores  = mutual_info_classif(X, y, random_state=42)
            score_dict = dict(zip(X.columns, mi_scores))
        except Exception as e:
            print(f"[WARNING] MI scoring failed: {e}")
            score_dict = {col: 0 for col in X.columns}

        return score_dict

    def detect_redundant_columns(self):
        numerical_cols = [
            col for col, info in self.profile.items()
            if info['type'] == 'numerical' and col != self.target
        ]
        redundant = set()

        if len(numerical_cols) < 2:
            return redundant

        corr_matrix = self.df[numerical_cols].corr(method='pearson')

        print("\n[AGENT] Checking for redundant variables...")
        for i in range(len(numerical_cols)):
            for j in range(i + 1, len(numerical_cols)):
                col_a = numerical_cols[i]
                col_b = numerical_cols[j]
                corr  = abs(corr_matrix.loc[col_a, col_b])

                if corr >= REDUNDANCY_THRESHOLD:
                    redundant.add(col_b)
                    print(f"   [REDUNDANT] '{col_a}' & '{col_b}' "
                          f"(r={corr:.3f}) → skipping '{col_b}'")

        if not redundant:
            print("   [OK] No redundant variables detected.")

        return redundant

    def generate(self):
        scores    = self.compute_priority_scores()
        redundant = self.detect_redundant_columns()
        hypotheses = []

        for col in self.profile.keys():
            if col == self.target:
                continue
            if col in redundant:
                print(f"   [SKIPPED] '{col}' is redundant.")
                continue

            hypotheses.append({
                'var1'           : col,
                'var2'           : self.target,
                'type1'          : self.profile[col]['type'],
                'type2'          : self.profile[self.target]['type'],
                'priority_score' : scores.get(col, 0),
                'hypothesis_text': f"Does '{col}' significantly affect '{self.target}'?"
            })

        hypotheses.sort(key=lambda x: x['priority_score'], reverse=True)

        print(f"\n[AGENT] {len(hypotheses)} hypotheses ranked "
              f"({len(redundant)} redundant excluded).")
        print("[AGENT] Top 5 by priority:")
        for h in hypotheses[:5]:
            print(f"   → {h['hypothesis_text']} "
                  f"(score={h['priority_score']:.4f})")

        return hypotheses