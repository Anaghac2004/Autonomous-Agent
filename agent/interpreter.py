from config import BONFERRONI_THRESHOLD, EFFECT_SMALL, EFFECT_MEDIUM, EFFECT_LARGE

class Interpreter:
    def format_p(self, p):
        if p == 0.0:
            return "< 1e-300 (effectively zero)"
        elif p < 0.0001:
            return f"{p:.2e}"
        return f"{p:.4f}"

    def effect_label(self, effect_size, test_type):
        if test_type == 'anova':
            if effect_size >= 0.14:  return "Large Effect"
            elif effect_size >= 0.06: return "Medium Effect"
            elif effect_size >= 0.01: return "Small Effect"
            return "Negligible Effect"
        else:
            if effect_size >= EFFECT_LARGE:  return "Large Effect"
            elif effect_size >= EFFECT_MEDIUM: return "Medium Effect"
            elif effect_size >= EFFECT_SMALL:  return "Small Effect"
            return "Negligible Effect"

    def interpret(self, var1, var2, result, corrected=True):
        p         = result['p_value']
        test      = result['test']
        threshold = BONFERRONI_THRESHOLD if corrected else 0.05
        sig       = p < threshold
        status    = "✅ SIGNIFICANT" if sig else "❌ NOT SIGNIFICANT"
        p_str     = self.format_p(p)

        effect    = result.get('effect_size', None)
        eff_name  = result.get('effect_size_name', '')
        eff_label = self.effect_label(effect, test) if effect is not None else ''
        eff_str   = f"{eff_name}={effect} [{eff_label}]" if effect is not None else ''

        if 'error' in result:
            return f"[⚠️ ERROR] '{var1}' vs '{var2}': {result['error']}"

        if test == 'chi_square':
            chi2 = result.get('statistic', 'N/A')
            return (f"[{status}] '{var1}' and '{var2}' show a significant association "
                    f"(chi2={chi2}, p={p_str}, {eff_str})")

        elif test == 'pearson':
            r         = result.get('r', 0)
            direction = "positive" if r > 0 else "negative"
            return (f"[{status}] '{var1}' has a {direction} correlation "
                    f"with '{var2}' (r={r}, p={p_str}, {eff_str})")

        elif test == 'anova':
            f = result.get('f_statistic', 'N/A')
            return (f"[{status}] '{var1}' groups differ significantly on '{var2}' "
                    f"(F={f}, p={p_str}, {eff_str})")

        elif test == 'logistic_regression':
            coef      = result.get('coefficient', 0)
            direction = "increases" if coef > 0 else "decreases"
            return (f"[{status}] '{var1}' {direction} likelihood of '{var2}' "
                    f"(coef={coef}, p={p_str}, {eff_str})")

        return f"[{status}] '{var1}' vs '{var2}' → p={p_str}, {eff_str}"