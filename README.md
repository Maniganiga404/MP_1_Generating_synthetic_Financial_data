# Generating Synthetic Financial Information for FIP-AA/FIU-Based Underwriting Systems

## 1. Project Overview

This project focuses on generating realistic synthetic financial information for Financial Information Providers (FIPs), Account Aggregators (AAs), and Financial Information Users (FIUs).

The system generates synthetic customer profiles, financial information, account summaries, and transaction histories that resemble banking behaviour without using actual customer financial records.

The generated data can support future machine learning projects, particularly financial analysis and credit-risk research.

The project combines customer archetype modelling, financial profile generation, transaction simulation, temporal modelling, account balance simulation, data export, and statistical validation.

## 2. Project Objectives

- Generate synthetic customers using different financial archetypes.
- Generate financial profiles based on customer characteristics.
- Simulate financial transactions over multiple months.
- Model transaction timing using Poisson and Hawkes processes.
- Simulate account balances and overdraft behaviour.
- Export financial information in CSV, JSON, and ReBIT-inspired XML formats.
- Validate data quality and financial consistency.
- Analyse financial patterns using statistical methods and visualizations.

## 3. Customer Archetypes

The system currently supports six customer archetypes.

| Archetype | Description |
|---|---|
| A1 | Low-Income Salaried |
| A2 | Middle-Income Salaried |
| A3 | Middle-Income Self-Employed |
| A4 | High-Income Salaried |
| A5 | Low-Income Self-Employed |
| A6 | Gig / Freelance Worker |

The current experiment generates five customers per archetype, resulting in 30 synthetic customers.

Each archetype has its own financial characteristics, including income ranges, expense ratios, debt burden, and savings or investment behaviour.

## 4. System Architecture

The project follows a modular Python architecture.

```text
Generating-Synthetic-Financial-Information/
│
├── config/
│   ├── archetypes.json
│   ├── archetype_parameters.json
│   ├── account_settings.json
│   └── rebit_test_metadata.json
│
├── data/
│   └── generated/
│       ├── customers.csv
│       ├── financial_profiles.csv
│       ├── transactions.csv
│       ├── account_summary.csv
│       ├── synthetic_financial_data.json
│       ├── rebit_deposit_fi.xml
│       └── data_quality_report.csv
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
│       ├── statistical_validation.py
│       └── archetype_validation_report.py
│
├── main.py
├── demo.py
├── llm_main.py
├── requirements.txt
└── README.md
```

## 5. Methodology

### 5.1 Customer Generation

Customers are generated using predefined financial archetypes.

Each customer receives a unique synthetic customer ID and corresponding demographic and employment attributes.

### 5.2 Financial Profile Generation

Financial profiles include:

- Annual and monthly income.
- Housing expenses.
- Food expenses.
- Utility expenses.
- Transportation expenses.
- Debt burden.
- Business expenses.
- Work-related expenses.
- Discretionary spending.
- Savings.
- Investments.

Financial parameters vary according to the assigned customer archetype.

### 5.3 Transaction Generation

The transaction generator simulates financial activities such as:

- Salary credits.
- Business receipts.
- Gig and freelance income.
- Rent payments.
- Utility payments.
- Grocery purchases.
- Transportation expenses.
- Loan EMI payments.
- Savings and investments.
- Business-related expenses.
- Work-related expenses.

Transactions include timestamps, amounts, categories, payment modes, counterparties, narrations, transaction statuses, and running balances.

### 5.4 Temporal Modelling

Two temporal models are considered.

**Poisson Process**

Used as a baseline model in which events occur independently at a constant average rate.

**Hawkes Process**

Used to simulate clustered transaction behaviour in which previous events can increase the likelihood of subsequent events.

The Hawkes process is implemented using Ogata's thinning algorithm.

The temporal comparison evaluates:

- Event count distribution.
- Inter-arrival times.
- Burstiness.
- Short-gap transaction ratios.

### 5.5 Account Simulation

The system supports:

- NORMAL accounts.
- OVERDRAFT accounts.

Transaction statuses are assigned according to account balance rules.

Posted transactions affect account balances, whereas declined transactions do not.

## 6. Generated Dataset

The latest experiment generates the following dataset:

| Dataset | Records |
|---|---:|
| Customers | 30 |
| Financial Profiles | 30 |
| Account Summaries | 30 |
| Total Transactions | 7,305 |
| Posted Transactions | 7,266 |
| Declined Transactions | 39 |

The transaction history covers six months, from January to June 2026.

### Output Files

Generated files are stored inside `data/generated/`.

| File | Description |
|---|---|
| `customers.csv` | Synthetic customer information |
| `financial_profiles.csv` | Customer financial profiles |
| `transactions.csv` | Generated transaction histories |
| `account_summary.csv` | Account-level financial summaries |
| `synthetic_financial_data.json` | Combined synthetic financial dataset |
| `rebit_deposit_fi.xml` | ReBIT-inspired XML representation |
| `data_quality_report.csv` | Data quality validation results |

## 7. Data Validation

The project implements data quality and statistical validation checks to evaluate the generated financial information.

### 7.1 Data Quality Checks

- Account balance validation.
- Account overdraft policy validation.
- Transaction amount validation.
- Duplicate transaction detection.
- Timestamp validation.
- Required transaction field validation.

### 7.2 Statistical Validation

The following six checks are implemented:

1. Income consistency.
2. Essential expense consistency.
3. Customer ID consistency.
4. Positive transaction amount validation.
5. Transaction timestamp validation.
6. Account balance reconciliation.

**Latest statistical validation result: 6 out of 6 checks passed.**

### 7.3 Archetype Validation

The archetype validation module analyses financial and transaction patterns across all six customer archetypes.

It generates:

- Financial summaries by archetype.
- Transaction summaries by archetype.
- Transaction category distributions.
- Monthly cash-flow summaries.
- Financial comparison charts.
- Transaction comparison charts.
- Monthly credit trend charts.

## 8. Financial Analysis and Visualizations

The project produces statistical summaries and visualizations to understand the generated dataset.

### Financial Analysis

- Average monthly income.
- Average essential expenses.
- Average savings.
- Average investments.
- Total posted credits.
- Total posted debits.
- Transaction counts.
- Average transaction amount.

### Visualizations

- Customer distribution by archetype.
- Income distribution.
- Essential expense breakdown.
- Transaction distribution.
- Monthly cash-flow trends.
- Financial comparisons across archetypes.
- Transaction comparisons across archetypes.

Analysis reports and visualizations are stored in `docs/financial_analysis/`.

## 9. Installation and Execution

### Requirements

- Python 3.
- pandas.
- matplotlib.

### Step 1: Clone the repository

```bash
git clone https://github.com/Maniganiga404/MP_1_Generating_synthetic_Financial_data.git
```

Navigate into the project directory:

```bash
cd MP_1_Generating_synthetic_Financial_data
```

### Step 2: Create a virtual environment

```bash
python3 -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Generate synthetic financial data

```bash
python main.py
```

### Step 5: Run financial statistics

```bash
python -m src.analysis.financial_statistics
```

### Step 6: Run financial visualizations

```bash
python -m src.analysis.financial_analysis
```

### Step 7: Run statistical validation

```bash
python -m src.analysis.statistical_validation
```

### Step 8: Run archetype validation

```bash
python -m src.analysis.archetype_validation_report
```

### Step 9: Run temporal model comparison

```bash
python -m src.temporal.compare_temporal_models
```

## 10. Limitations

- The generated dataset is entirely synthetic and does not represent actual bank customers.
- The current experiment uses 30 customers, which is insufficient to establish broad population-level statistical fidelity.
- Financial behaviour is based on configured assumptions and simulation parameters.
- Monthly income patterns are relatively consistent across months and could benefit from additional variability.
- Hawkes process parameters require further calibration against suitable reference distributions.
- Synthetic transaction histories do not establish actual loan repayment outcomes.
- The XML output is a custom ReBIT-inspired representation. Successful XML parsing does not establish compliance with the official ReBIT Deposit FI schema.
- Further statistical evaluation is required before claiming real-world statistical fidelity.

## 11. Future Scope

- Increase the number of synthetic customers.
- Introduce additional customer archetypes.
- Improve financial behaviour and seasonal spending modelling.
- Calibrate temporal models using suitable reference distributions.
- Expand transaction categories and account types.
- Improve ReBIT schema compatibility through official XSD validation.
- Introduce privacy-preserving synthetic data evaluation.
- Use the generated dataset in a separate machine learning project for financial analysis and credit-risk research, with appropriately defined outcome labels.

## 12. Conclusion

This project establishes a modular synthetic financial information generation framework combining customer archetypes, financial profile generation, transaction simulation, temporal modelling, account behaviour simulation, data export, statistical validation, and financial analysis.

The framework generates structured synthetic financial datasets that can support future experimentation and research in financial services and machine learning.

It also provides a foundation for a separate credit-risk modelling project, where appropriately defined financial outcomes can be used for supervised learning.
