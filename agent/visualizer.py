import matplotlib
matplotlib.use('Agg')  # ← Required for GitHub Actions (no display)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import os

class Visualizer:
    def __init__(self, state):
        self.state = state

    def plot_insights(self):
        insights = self.state.significant_insights
        if not insights:
            return

        variables = [i['var1'] for i in insights]
        p_values  = [max(i['p_value'], 1e-320) for i in insights]
        log_p     = [-np.log10(p) for p in p_values]
        colors    = ['#2ecc71' if p < 1e-10 else '#f39c12' for p in p_values]

        fig, ax = plt.subplots(figsize=(12, 6))
        ax.barh(variables, log_p, color=colors,
                edgecolor='black', height=0.6)
        ax.axvline(x=-np.log10(0.05), color='red',
                   linestyle='--', linewidth=1.5, label='p=0.05')
        ax.set_xlabel('-log10(p-value)  →  Higher = More Significant',
                      fontsize=12)
        ax.set_title('Autonomous Hypothesis Testing Agent\n'
                     'Significant Variables vs Income',
                     fontsize=14, fontweight='bold')
        ax.invert_yaxis()

        green  = mpatches.Patch(color='#2ecc71',
                                label='Extremely Significant (p < 1e-10)')
        orange = mpatches.Patch(color='#f39c12',
                                label='Significant (p < 0.05)')
        ax.legend(handles=[green, orange], loc='lower right')

        plt.tight_layout()
        os.makedirs("reports", exist_ok=True)
        plt.savefig('reports/agent_insights.png', dpi=150, bbox_inches='tight')
        plt.close()
        print("[AGENT] Chart saved: reports/agent_insights.png")

    def plot_summary_pie(self):
        s      = self.state.summary()
        sizes  = [s['significant'], s['not_significant']]
        labels = ['Significant', 'Not Significant']
        colors = ['#2ecc71', '#e74c3c']
        sizes  = [max(v, 0) for v in sizes]

        if sum(sizes) == 0:
            return

        fig, ax = plt.subplots(figsize=(6, 6))
        ax.pie(sizes, labels=labels, colors=colors,
               autopct='%1.1f%%', startangle=90,
               wedgeprops={'edgecolor': 'white', 'linewidth': 2})
        ax.set_title('Hypothesis Testing Results Summary',
                     fontsize=13, fontweight='bold')
        plt.tight_layout()
        plt.savefig('reports/agent_summary_pie.png',
                    dpi=150, bbox_inches='tight')
        plt.close()
        print("[AGENT] Pie chart saved: reports/agent_summary_pie.png")