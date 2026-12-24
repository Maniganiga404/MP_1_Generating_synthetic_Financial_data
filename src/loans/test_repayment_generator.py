
import pandas as pd

from src.loans.repayment_generator import RepaymentGenerator


# Load generated loan applications
loan_df = pd.read_csv(
    "data/generated/loan_applications.csv"
)

# Convert CSV records into dictionaries
loan_applications = loan_df.to_dict(
    orient="records"
)

print("Total Loan Applications:", len(loan_applications))

print(
    "Approved Loans:",
    (loan_df["loan_status"] == "APPROVED").sum()
)


# Initialize repayment generator
generator = RepaymentGenerator(
    config_path="config/loan_parameters.json",
    seed=42
)


# Generate repayment records
repayments = generator.generate_repayments(
    loan_applications
)


# Export repayment history
generator.export_to_csv(
    repayments
)


# Display sample records
print("\nSAMPLE REPAYMENT RECORDS")
print("=" * 70)

for repayment in repayments[:10]:
    print(repayment)
