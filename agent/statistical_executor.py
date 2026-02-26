import pandas as pd
import numpy as np
from scipy.stats import chi2_contingency, f_oneway, pearsonr
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder

class StatisticalExecutor:
    def run(self, df, var1, var2, test_type):
        try:
            if test_type == 'chi_square':
                return self._chi_square(df, var1, var2)
            elif test_type == 'pearson_correlation':
                return self._pearson(df, var1, var2)
            elif test_type == 'anova':
                return self._anova(df, var1, var2)
            elif test_type == 'logistic_regression':
                return self._logistic(df, var1, var2)
            else:
                return self._chi_square(df, var1, var2)
        except Exception as e:
            return {'test': test_type, 'p_value': 1.0, 'error': str(e)}

    def _cramers_v(self, chi2, n, r, k):
        try:
            v = np.sqrt(chi2 / (n * (min(r, k) - 1)))
            return round(float(v), 4)
        except Exception:
            return 0.0

    def _chi_square(self, df, var1, var2):
        ct = pd.crosstab(df[var1], df[var2])
        chi2, p, dof, _ = chi2_contingency(ct)
        n          = ct.values.sum()
        r, k       = ct.shape
        cramers_v  = self._cramers_v(chi2, n, r, k)
        return {
            'test'             : 'chi_square',
            'p_value'          : float(p),
            'statistic'        : round(float(chi2), 4),
            'dof'              : dof,
            'effect_size'      : cramers_v,
            'effect_size_name' : "Cramér's V"
        }

    def _eta_squared(self, df, cat_col, num_col):
        try:
            grand_mean = df[num_col].mean()
            groups     = [df[df[cat_col] == g][num_col].dropna()
                          for g in df[cat_col].unique()]
            ss_between = sum(len(g) * (g.mean() - grand_mean) ** 2
                             for g in groups)
            ss_total   = sum((x - grand_mean) ** 2
                             for g in groups for x in g)
            return round(float(ss_between / ss_total) if ss_total > 0 else 0.0, 4)
        except Exception:
            return 0.0

    def _anova(self, df, var1, var2):
        if df[var1].dtype == 'object':
            cat_col, num_col = var1, var2
        else:
            cat_col, num_col = var2, var1

        groups = [df[df[cat_col] == g][num_col].dropna()
                  for g in df[cat_col].unique()]
        groups = [g for g in groups if len(g) > 1]

        if len(groups) < 2:
            return {'test': 'anova', 'p_value': 1.0,
                    'f_statistic': 0.0, 'effect_size': 0.0,
                    'effect_size_name': 'Eta Squared'}

        f, p   = f_oneway(*groups)
        eta2   = self._eta_squared(df, cat_col, num_col)
        return {
            'test'             : 'anova',
            'p_value'          : float(p),
            'f_statistic'      : round(float(f), 4),
            'effect_size'      : eta2,
            'effect_size_name' : 'Eta Squared'
        }

    def _pearson(self, df, var1, var2):
        data  = df[[var1, var2]].dropna()
        r, p  = pearsonr(data[var1], data[var2])
        return {
            'test'             : 'pearson',
            'p_value'          : float(p),
            'r'                : round(float(r), 4),
            'effect_size'      : round(abs(float(r)), 4),
            'effect_size_name' : 'Pearson r'
        }

    def _logistic(self, df, var1, var2):
        data = df[[var1, var2]].dropna().copy()
        le   = LabelEncoder()

        if data[var1].dtype == 'object':
            data[var1] = le.fit_transform(data[var1].astype(str))
        if data[var2].dtype == 'object':
            data[var2] = le.fit_transform(data[var2].astype(str))

        X     = data[[var1]].values
        y     = data[var2].values
        model = LogisticRegression(max_iter=300, random_state=42)
        model.fit(X, y)

        coef  = model.coef_[0][0]
        ct    = pd.crosstab(df[var1], df[var2])
        _, p, _, _ = chi2_contingency(ct)

        return {
            'test'             : 'logistic_regression',
            'p_value'          : float(p),
            'coefficient'      : round(float(coef), 4),
            'accuracy'         : round(float(model.score(X, y)), 4),
            'effect_size'      : round(abs(float(coef)), 4),
            'effect_size_name' : 'Coefficient |β|'
        }