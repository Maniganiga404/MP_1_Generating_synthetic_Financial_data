
import json

from src.loans.loan_generator import LoanGenerator


# Load existing synthetic financial data
with open(
    "data/generated/synthetic_financial_data.json",
    "r"
) as file:
    financial_data = json.load(file)


# Extract customer records
customers = [
    record["customer"]
    for record in financial_data
]


print("Total Customers:", len(customers))


# Initialize loan generator
generator = LoanGenerator(
    config_path="config/loan_parameters.json",
    seed=42
)


# Generate loan applications
loan_applications = generator.generate_loan_applications(
    customers
)


# Export applications
generator.export_to_csv(
    loan_applications
)


# Display sample applications
print("\nSAMPLE LOAN APPLICATIONS")
print("=" * 60)

for application in loan_applications[:10]:
    print(application)
