
import pandas as pd

from src.loans.loan_outcome_generator import LoanOutcomeGenerator


# Load loan applications
loan_df = pd.read_csv(
    "data/generated/loan_applications.csv"
)

loan_applications = loan_df.to_dict(
    orient="records"
)


# Load repayment history
repayment_df = pd.read_csv(
    "data/generated/repayment_history.csv"
)

repayments = repayment_df.to_dict(
    orient="records"
)


print("Total Loan Applications:", len(loan_applications))
print("Total Repayment Records:", len(repayments))


# Initialize outcome generator
generator = LoanOutcomeGenerator()


# Generate loan outcomes
outcomes = generator.generate_loan_outcomes(
    loan_applications,
    repayments
)


# Export outcomes
generator.export_to_csv(
    outcomes
)


# Display sample outcomes
print("\nSAMPLE LOAN OUTCOMES")
print("=" * 70)

for outcome in outcomes[:10]:
    print(outcome)
