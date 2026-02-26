import os
import sys
import io
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'agent'))

from config               import MAX_ITERATIONS, MAX_INSIGHTS, BONFERRONI_THRESHOLD
from data_collector       import DataCollector
from data_loader          import DataLoader
from hypothesis_generator import HypothesisGenerator
from decision_engine      import DecisionEngine
from statistical_executor import StatisticalExecutor
from llm_interpreter      import LLMInterpreter
from interpreter          import Interpreter
from state_manager        import StateManager
from report_generator     import ReportGenerator
from visualizer           import Visualizer


class AutonomousHypothesisTestingAgent:
    def __init__(self):
        self.collector   = DataCollector()
        self.loader      = DataLoader()
        self.state       = StateManager()
        self.engine      = DecisionEngine()
        self.executor    = StatisticalExecutor()
        self.llm         = LLMInterpreter()
        self.interpreter = Interpreter()
        self.run_time    = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    def run(self):
        print("\n" + "=" * 70)
        print("     AUTONOMOUS HYPOTHESIS TESTING AGENT — STARTING")
        print(f"     Timestamp : {self.run_time}")
        print(f"     Mode      : Fully Automatic — No Human Intervention")
        print(f"     Bonferroni: {BONFERRONI_THRESHOLD:.5f}")
        print("=" * 70)

        # Phase 1 — Fetch fresh data automatically from internet
        df = self.collector.fetch()

        # Phase 2 — Clean
        df = self.loader.clean(df)

        # Phase 3 — Profile
        profile = self.loader.profile_data()

        # Phase 4 — Generate ranked hypotheses with redundancy check
        generator  = HypothesisGenerator(profile, df)
        hypotheses = generator.generate()

        print(f"\n[AGENT] Loop starting | "
              f"Stop: {MAX_ITERATIONS} tests OR {MAX_INSIGHTS} insights\n")

        # Phase 5 — Autonomous loop
        for hypothesis in hypotheses:

            if self.state.iterations >= MAX_ITERATIONS:
                print("[AGENT] ⛔ Max iterations reached.")
                break
            if len(self.state.significant_insights) >= MAX_INSIGHTS:
                print("[AGENT] ✅ Enough insights found. Stopping.")
                break

            var1 = hypothesis['var1']
            var2 = hypothesis['var2']

            if self.state.already_tested(var1, var2):
                continue

            test_type = self.engine.select_test(
                hypothesis['type1'], hypothesis['type2']
            )
            print(self.engine.explain_choice(
                hypothesis['type1'], hypothesis['type2'], test_type
            ))

            result    = self.executor.run(df, var1, var2, test_type)
            eff_label = self.interpreter.effect_label(
                result.get('effect_size', 0), test_type
            )

            # LLM interpretation (Groq) — falls back to rule-based if no key
            insight = self.llm.interpret(var1, var2, result, eff_label)
            print(f"   💬 {insight}\n")

            self.state.record(var1, var2, result, insight)

        # Phase 6 — Report
        reporter = ReportGenerator(self.state)
        reporter.generate()
        self._save_report(reporter)

        # Phase 7 — Charts
        visualizer = Visualizer(self.state)
        visualizer.plot_insights()
        visualizer.plot_summary_pie()

        print(f"\n[AGENT] ✅ Complete. Reports saved to /reports/")
        print(f"[AGENT] Next auto-run: Next Monday 9:00 AM UTC")

    def _save_report(self, reporter):
        os.makedirs("reports", exist_ok=True)
        path = f"reports/report_{self.run_time}.txt"

        buffer     = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = buffer
        reporter.generate()
        sys.stdout = old_stdout
        content    = buffer.getvalue()

        with open(path, 'w', encoding='utf-8') as f:
            f.write(f"Autonomous Hypothesis Testing Agent\n")
            f.write(f"Run Timestamp : {self.run_time}\n")
            f.write(f"Mode          : Fully Automatic\n")
            f.write("=" * 70 + "\n")
            f.write(content)

        print(f"[AGENT] 📄 Report saved: {path}")


if __name__ == "__main__":
    agent = AutonomousHypothesisTestingAgent()
    agent.run()