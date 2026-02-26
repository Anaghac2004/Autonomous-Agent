class DecisionEngine:
    def select_test(self, type1, type2):
        mapping = {
            ('numerical',   'binary')     : 'logistic_regression',
            ('binary',      'numerical')  : 'logistic_regression',
            ('numerical',   'numerical')  : 'pearson_correlation',
            ('categorical', 'binary')     : 'chi_square',
            ('binary',      'categorical'): 'chi_square',
            ('categorical', 'categorical'): 'chi_square',
            ('binary',      'binary')     : 'chi_square',
            ('categorical', 'numerical')  : 'anova',
            ('numerical',   'categorical'): 'anova',
        }
        test = mapping.get((type1, type2))
        if not test:
            if 'categorical' in [type1, type2]:
                test = 'chi_square'
            else:
                test = 'logistic_regression'
        return test

    def explain_choice(self, type1, type2, test):
        return (f"[DECISION ENGINE] '{type1}' vs '{type2}' "
                f"→ Test selected: {test.upper()}")