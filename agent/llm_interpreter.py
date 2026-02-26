import os
from groq import Groq

class LLMInterpreter:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            print("[LLM] ⚠️ GROQ_API_KEY not set. Using rule-based fallback.")
            self.client = None
        else:
            self.client = Groq(api_key=api_key)
            print("[LLM] ✅ Groq LLM connected.")

    def interpret(self, var1, var2, result, effect_label):
        if self.client is None:
            return self._rule_based(var1, var2, result, effect_label)

        test     = result['test']
        p        = result['p_value']
        effect   = result.get('effect_size', 'N/A')
        eff_name = result.get('effect_size_name', '')
        stat     = (result.get('statistic') or
                    result.get('f_statistic') or
                    result.get('r', 'N/A'))

        prompt = f"""You are a data scientist analyzing the Adult Income Census dataset.
Statistical test result for '{var1}' vs 'income':
- Test: {test}
- p-value: {p}
- Effect size: {eff_name} = {effect} ({effect_label})
- Statistic: {stat}

Write ONE professional sentence (max 35 words) explaining:
1. If the association is significant
2. The practical strength of the effect
3. Real-world meaning for income prediction"""

        try:
            response = self.client.chat.completions.create(
                model="llama3-8b-8192",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=80,
                temperature=0.3
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"[LLM] API error: {e}. Using fallback.")
            return self._rule_based(var1, var2, result, effect_label)

    def _rule_based(self, var1, var2, result, effect_label):
        p        = result['p_value']
        test     = result['test']
        sig      = p < 0.00385
        status   = "✅ SIGNIFICANT" if sig else "❌ NOT SIGNIFICANT"
        effect   = result.get('effect_size', 'N/A')
        eff_name = result.get('effect_size_name', '')

        if test == 'chi_square':
            return (f"[{status}] '{var1}' and 'income': "
                    f"chi2={result.get('statistic')}, "
                    f"{eff_name}={effect} [{effect_label}]")
        elif test == 'anova':
            return (f"[{status}] '{var1}' vs 'income': "
                    f"F={result.get('f_statistic')}, "
                    f"{eff_name}={effect} [{effect_label}]")
        return f"[{status}] '{var1}' vs 'income' — {eff_name}={effect}"