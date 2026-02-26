from config import BONFERRONI_THRESHOLD

class ReportGenerator:
    def __init__(self, state):
        self.state = state

    def format_p(self, p):
        if p == 0.0:
            return "< 1e-300 (effectively zero)"
        elif p < 0.0001:
            return f"{p:.2e}"
        return f"{p:.4f}"

    def generate(self):
        print("\n" + "=" * 70)
        print("       AUTONOMOUS HYPOTHESIS TESTING AGENT — FINAL REPORT")
        print("=" * 70)

        s = self.state.summary()
        print(f"\n📊 EXECUTION SUMMARY")
        print(f"   Total Hypotheses Tested  : {s['total_tests']}")
        print(f"   Significant Findings     : {s['significant']}")
        print(f"   Non-Significant Results  : {s['not_significant']}")
        print(f"   Bonferroni Threshold     : {BONFERRONI_THRESHOLD:.5f}")

        print(f"\n🏆 TOP INSIGHTS — Ranked by Effect Size")
        print("-" * 70)

        ranked_by_effect = sorted(
            self.state.significant_insights,
            key=lambda x: x['result'].get('effect_size', 0),
            reverse=True
        )

        for i, item in enumerate(ranked_by_effect, 1):
            p_display = self.format_p(item['p_value'])
            effect    = item['result'].get('effect_size', 'N/A')
            eff_name  = item['result'].get('effect_size_name', '')
            print(f"\n  #{i}  Variable  : '{item['var1']}'")
            print(f"        Insight   : {item['insight']}")
            print(f"        p-value   : {p_display}")
            print(f"        {eff_name:12}: {effect}")

        print(f"\n📋 ALL TESTS RUN")
        print("-" * 70)
        for i, record in enumerate(self.state.all_results, 1):
            print(f"  {i:>2}. [{record['var1']} vs {record['var2']}] "
                  f"→ {record['insight']}")

        print("\n" + "=" * 70)
        print("  [AGENT] Autonomous analysis complete. Zero manual intervention.")
        print("=" * 70)