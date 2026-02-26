TARGET_COLUMN        = "income"
MAX_ITERATIONS       = 50
MAX_INSIGHTS         = 10
SIGNIFICANCE_LEVEL   = 0.05
BONFERRONI_N         = 13
BONFERRONI_THRESHOLD = SIGNIFICANCE_LEVEL / BONFERRONI_N

COLUMN_NAMES = [
    "age", "workclass", "fnlwgt", "education", "education_num",
    "marital_status", "occupation", "relationship", "race", "gender",
    "capital_gain", "capital_loss", "hours_per_week", "native_country", "income"
]

EXCLUDE_COLUMNS      = ["fnlwgt"]
REDUNDANCY_THRESHOLD = 0.85
EFFECT_SMALL         = 0.1
EFFECT_MEDIUM        = 0.3
EFFECT_LARGE         = 0.5