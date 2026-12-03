COLUMNS: list[str] = [
    "checking_status",
    "duration",
    "credit_history",
    "purpose",
    "credit_amount",
    "savings",
    "employment_since",
    "installment_rate",
    "personal_status",
    "other_debtors",
    "residence_since",
    "property",
    "age",
    "other_installments",
    "housing",
    "existing_credits",
    "job",
    "num_dependents",
    "telephone",
    "foreign_worker",
    "target",
]

COST_FP: int = 1
COST_FN: int = 5

VALID_CATEGORIES: dict[str, set[str]] = {
    "checking_status": {"A11", "A12", "A13", "A14"},
    "credit_history": {"A30", "A31", "A32", "A33", "A34"},
    "purpose": {"A40", "A41", "A42", "A43", "A44", "A45", "A46", "A47", "A48", "A49", "A410"},
    "savings": {"A61", "A62", "A63", "A64", "A65"},
    "employment_since": {"A71", "A72", "A73", "A74", "A75"},
    "personal_status": {"A91", "A92", "A93", "A94", "A95"},
    "other_debtors": {"A101", "A102", "A103"},
    "property": {"A121", "A122", "A123", "A124"},
    "other_installments": {"A141", "A142", "A143"},
    "housing": {"A151", "A152", "A153"},
    "job": {"A171", "A172", "A173", "A174"},
    "telephone": {"A191", "A192"},
    "foreign_worker": {"A201", "A202"},
}
