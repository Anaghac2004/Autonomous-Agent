class StateManager:
    def __init__(self):
        self.tested_pairs         = []
        self.all_results          = []
        self.significant_insights = []
        self.iterations           = 0

    def already_tested(self, var1, var2):
        return ((var1, var2) in self.tested_pairs or
                (var2, var1) in self.tested_pairs)

    def record(self, var1, var2, result, insight):
        self.tested_pairs.append((var1, var2))
        self.iterations += 1
        self.all_results.append({
            'var1'   : var1,
            'var2'   : var2,
            'result' : result,
            'insight': insight
        })
        if result['p_value'] < 0.05:
            self.significant_insights.append({
                'var1'   : var1,
                'var2'   : var2,
                'insight': insight,
                'p_value': result['p_value'],
                'result' : result
            })

    def summary(self):
        return {
            'total_tests'    : self.iterations,
            'significant'    : len(self.significant_insights),
            'not_significant': self.iterations - len(self.significant_insights)
        }