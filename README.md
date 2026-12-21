
# Generating Synthetic Financial Information for FIP-AA/FIU-Based Underwriting Systems

## 1. Project Overview

This project focuses on generating realistic synthetic financial information for Financial Information Providers (FIPs), Account Aggregators (AAs), and Financial Information Users (FIUs).

The system generates synthetic customer profiles, financial information, and transaction histories that resemble real-world banking behaviour without using actual customer financial records.

The generated data can be used in future machine learning projects, particularly for financial analysis, credit-risk research, and underwriting model development.

## 2. Objectives

- Generate synthetic customers using different financial archetypes.
- Generate realistic financial profiles based on customer characteristics.
- Simulate financial transactions over multiple months.
- Model realistic transaction timing using Poisson and Hawkes processes.
- Simulate account balances and overdraft behaviour.
- Export generated financial information in CSV, JSON, and ReBIT-inspired XML formats.
- Validate data quality and financial consistency.
- Analyse generated financial patterns using statistical methods and visualizations.

## 3. Customer Archetypes

The system currently supports three customer archetypes:

| Archetype | Description |
|---|---|
| A1 | Low-Income Salaried |
| A2 | Middle-Income Salaried |
| A3 | Middle-Income Self-Employed |

The project generates 10 customers per archetype, resulting in 30 synthetic customers.

## 4. System Architecture

The project is organized into the following modules:

```text
project/
│
├── config/
│   ├── archetypes.json
│   ├── archetype_parameters.json
│   ├── account_settings.json
│   └── rebit_test_metadata.json
│
├── data/
│   └── generated/
│
├── docs/
│   ├── temporal_analysis/
│   └── financial_analysis/
│
├── src/
│   ├── archetypes/
│   │   ├── archetype_engine.py
│   │   ├── customer_generator.py
│   │   └── financial_profile_generator.py
│   │
│   ├── transactions/
│   │   ├── transaction_generator.py
│   │   ├── data_exporter.py
│   │   └── data_quality_report.py
│   │
│   ├── temporal/
│   │   ├── hawkes_generator.py
│   │   └── compare_temporal_models.py
│   │
│   └── analysis/
│       ├── financial_statistics.py
│       ├── financial_analysis.py
│       └── statistical_validation.py
│
├── main.py
├── demo.py
├── llm_main.py
├── requirements.txt
└── README.md
```

## 5. Methodology

### 5.1 Customer Generation

Customers are generated using predefined financial archetypes. Each customer receives a unique synthetic customer ID and corresponding demographic and employment attributes.

### 5.2 Financial Profile Generation

Financial profiles include:

- Annual and monthly income.
- Housing expenses.
- Food expenses.
- Utility expenses.
- Transportation expenses.
- Debt burden.
- Business expenses.
- Discretionary spending.
- Savings.
- Investments.

The financial profile parameters vary according to the assigned customer archetype.

### 5.3 Transaction Generation

The transaction generator simulates financial activities such as:

- Salary credits.
- Business receipts.
- Rent payments.
- Utility payments.
- Grocery purchases.
- Transportation expenses.
- Loan EMI payments.
- Savings and investments.
- Business-related expenses.

Transactions include timestamps, amounts, categories, payment modes, counterparties, narrations, transaction statuses, and running balances.

### 5.4 Temporal Modelling

Two temporal models are considered:

**Poisson Process**

Used as a baseline model where events occur independently at a constant average rate.

**Hawkes Process**

Used to simulate clustered transaction behaviour in which previous events can increase the likelihood of subsequent events.

The Hawkes process is implemented using Ogata's thinning algorithm.

### 5.5 Account Simulation

The system supports:

- NORMAL accounts.
- OVERDRAFT accounts.

Transaction statuses are assigned according to account balance rules. Declined transactions do not affect the running balance.

## 6. Generated Dataset

The current experiment generates:

| Dataset | Records |
|---|---:|
| Customers | 30 |
| Financial Profiles | 30 |
| Transactions | 6,913 |
| Account Summaries | 30 |

The generated transaction history covers six months, from January to June 2026.

### Output Files

The following files are generated inside `data/generated/`:

- `customers.csv`
- `financial_profiles.csv`
- `transactions.csv`
- `account_summary.csv`
- `synthetic_financial_data.json`
- `rebit_deposit_fi.xml`
- `data_quality_report.csv`

The XML output is a custom ReBIT-inspired synthetic representation and should not be considered officially schema-compliant or production-ready FIP data.

## 7. Data Validation

The project implements data quality and statistical validation checks.

### Data Quality Checks

- Account balance validation.
- Account overdraft policy validation.
- Transaction amount validation.
- Duplicate transaction detection.
- Timestamp validation.
- Required transaction field validation.

### Statistical Validation Checks

The following six checks are currently implemented:

1. Income consistency.
2. Essential expense consistency.
3. Customer ID consistency.
4. Positive transaction amount validation.
5. Transaction timestamp validation.
6. Account balance reconciliation.

Latest validation result:

**6 out of 6 statistical validation checks passed.**

## 8. Analysis and Visualizations

### Temporal Analysis

Poisson and Hawkes models are compared using:

- Event count distribution.
- Inter-arrival time distribution.
- Burstiness.
- Short-gap transaction ratios.

The comparison uses 100 generated datasets for each model.

### Financial Analysis

The project generates visualizations for:

- Customer distribution by archetype.
- Monthly income distribution.
- Essential expense breakdown.
- Transaction type distribution.
- Monthly credit versus debit.

Numerical financial statistics are also generated.

## 9. Installation and Execution

### Requirements

- Python 3
- pandas
- matplotlib

### Setup

Clone or download the project.

Create a virtual environment:

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate synthetic financial data:

```bash
python main.py
```

Run financial statistics:

```bash
python -m src.analysis.financial_statistics
```

Run financial visualizations:

```bash
python -m src.analysis.financial_analysis
```

Run statistical validation:

```bash
python -m src.analysis.statistical_validation
```

Run temporal model comparison:

```bash
python -m src.temporal.compare_temporal_models
```

## 10. Limitations

- The generated dataset is synthetic and does not represent actual bank customers.
- Only three customer archetypes are currently implemented.
- The generated financial patterns are based on configured assumptions and simulation parameters.
- Synthetic transaction histories do not establish actual loan repayment outcomes.
- The XML output is ReBIT-inspired and is not an officially validated production FIP response.
- Further calibration against suitable reference distributions is required before claiming real-world statistical fidelity.

## 11. Future Scope

- Introduce additional customer archetypes.
- Improve financial behaviour modelling.
- Calibrate temporal models to match realistic transaction frequencies.
- Expand transaction categories and account types.
- Improve ReBIT schema compatibility.
- Introduce privacy-preserving synthetic data evaluation.
- Use the generated data in a separate machine learning project for financial analysis and credit-risk research, with appropriately defined outcome labels.

## 12. Conclusion

This project establishes a modular synthetic financial data generation framework that combines customer archetypes, financial profile generation, transaction simulation, temporal modelling, account behaviour simulation, data export, and validation.

It provides a foundation for future research and development involving synthetic financial datasets and machine learning applications in financial services.
