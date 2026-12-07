# E-commerce Sales Analysis | ETL Pipeline

**Author:** Alexia Tzaka  

## 1. Project Overview

This project implements an automated ETL pipeline to process online retail transactions and load them into a PostgreSQL data warehouse using a Star Schema.

The pipeline performs data extraction, cleaning, transformation, loading and validation.

## 2. Dataset

**Source:** [Online Retail Dataset - Kaggle](https://www.kaggle.com/datasets/lakshmi25npathi/online-retail-dataset)

- Original format: Excel (.xlsx)
- Period: December 2009 - December 2011
- Original records: 1,067,371
- Original columns: 8

The two Excel worksheets are combined into a single CSV file for efficient processing.

The dataset must be downloaded separately and is not included in this repository.

## 3. Technologies

- Python
- Pandas
- SQLAlchemy
- PostgreSQL
- psycopg2
- openpyxl
- JupyterLab
- Git & GitHub

## 4. ETL Architecture

![ETL Pipeline Flowchart](documentation/etl_flow.png)

The pipeline follows these stages:

1. **Source Preparation:** Combine Excel worksheets into CSV.
2. **Extraction:** Read CSV into a Pandas DataFrame.
3. **Cleaning:** Standardize data types and exclude non-sales records.
4. **Transformation:** Calculate transaction amounts and derive analytical fields.
5. **Loading:** Load data into PostgreSQL using a Star Schema.
6. **Validation:** Verify record counts and foreign key mappings.

The pipeline is orchestrated by `main.py`.

## 5. Data Cleaning

The following rules were applied:

- Converted Customer ID to nullable Int64.
- Converted InvoiceDate to datetime.
- Standardized country names while preserving original values.
- Excluded records with non-positive prices.
- Excluded one inconsistent manual transaction.
- Removed exact duplicate records.
- Preserved cancellations for net sales analysis.
- Retained missing Customer IDs using an Unknown Customer mapping.

### Cleaning Results

| Category | Records |
|---|---:|
| Original records | 1,067,371 |
| Excluded non-sales | 6,208 |
| Removed duplicates | 34,147 |
| Final clean records | 1,027,016 |

**Note:** Exact duplicate removal is based on a documented assumption because the source does not provide a unique invoice-line identifier.

Detailed cleaning rules are available in [cleaning_rules.md](documentation/cleaning_rules.md).

## 6. Data Warehouse

The PostgreSQL data warehouse uses a Star Schema.

### Dimension Tables

- `dim_product`: 4,932 product records
- `dim_customer`: 5,940 customer dimension records
- `dim_date`: 604 unique  transaction records

The fact table references the dimension tables through product, customer and date foreign keys.

Missing Customer IDs are associated with a dedicated Unknown Customer dimension record.

The database schema is defined in `sql_scripts/create_tables.sql`.

## 7. Installation

### Prerequisites

- Python 3.11 or later
- PostgreSQL
- Git

### Clone Repository

```bash
git clone https://github.com/alexiatz1011/ecommerce-etl-pipeline.git
cd ecommerce-etl-pipeline
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Prepare Dataset

Download the Online Retail II dataset from Kaggle.

Place the Excel file in:

```text
data/source/online_retail_II.xlsx
```

The pipeline automatically generates the combined CSV file if it does not already exist.

### PostgreSQL Setup

Create a local PostgreSQL database named:

```text
ecommerce_db
```

Default connection settings:

- Host: `localhost`
- Port: `5432`
- Username: `postgres`
- Database: `ecommerce_db`

The PostgreSQL password is requested securely during execution using `getpass()`.

If your database configuration differs, update the connection settings in `main.py`.

## 8. Run the Pipeline

From the project root directory, execute:

```bash
python main.py
```

The pipeline automatically:

1. Prepares the CSV if it does not exist.
2. Extracts the source data.
3. Applies cleaning and transformation rules.
4. Creates PostgreSQL tables if needed.
5. Performs a transactional Full Refresh.
6. Validates the loaded record counts.

**Important:** Full Refresh replaces existing data in the four project tables. Use a dedicated PostgreSQL database.

If the original Excel file changes, the existing CSV must be regenerated before running the pipeline.

## 9. Data Validation

The following checks were completed:

- Source and processed record reconciliation.
- Duplicate and missing-value checks.
- Foreign key mapping validation.
- PostgreSQL record count validation.
- SQL JOIN validation.
- Successful repeated pipeline execution in a test database.

### Financial Reconciliation

| Source | Total Amount |
|---|---:|
| Pandas | 19,013,836.27 |
| PostgreSQL | 19,013,836.25 |
| Difference | 0.02 |

A minor discrepancy was observed. Rounding is a possible explanation, but the exact cause has not been confirmed.

## 10. SQL Analysis

Three analytical SQL queries are provided:

1. **Top 10 Products:** Products ranked by gross sales.
2. **Monthly Sales Performance:** Gross and net sales by month.
3. **Cancellation Impact:** Annual cancellation amounts and net sales.

SQL files:

- `sql_scripts/create_tables.sql`
- `sql_scripts/validation_queries.sql`

## 11. Project Structure

```text
ecommerce-etl-pipeline/
│
├── data/
│   └── source/
│
├── notebooks/
│   ├── 01_prepare_source.ipynb
│   ├── 02_data_exploration.ipynb
│   ├── 03_data_cleaning.ipynb
│   ├── 04_data_transformation.ipynb
│   └── 05_data_modeling.ipynb
│
├── etl_scripts/
│   ├── prepare_source.py
│   ├── extract.py
│   ├── transform.py
│   └── load_to_postgres.py
│
├── sql_scripts/
│   ├── create_tables.sql
│   └── validation_queries.sql
│
├── documentation/
│   ├── etl_flow.png
│   └── cleaning_rules.md
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

## 12. Project Limitations

- The source dataset is static.
- Full Refresh was selected because the dataset is static and lacks a unique transaction-line identifier.
- Exact duplicate removal is based on an assumption.
- Product descriptions are standardized using the most frequent description per StockCode and have not been individually validated.
- Missing Customer IDs are mapped to an Unknown Customer dimension record.
- Excluded and duplicate records are retained in memory during processing but are not exported to separate files.
- The pipeline requires a locally configured PostgreSQL database.
- Source CSV regeneration is required when the original Excel changes.
