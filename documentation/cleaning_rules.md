# Data Cleaning Rules

## E-commerce Sales ETL Pipeline

### 1. Data Type Standardization
- Converted Customer ID to nullable Int64.
- Converted InvoiceDate to datetime.

### 2. Country Standardization
- EIRE → Ireland
- RSA → South Africa
- Preserved original Country values.

### 3. Non-Sales Records
- Excluded 6,207 records with Price <= 0.
- Excluded 1 inconsistent manual transaction (C496350).
- Preserved excluded records separately during processing.

### 4. Duplicate Removal
- Removed 34,147 exact duplicate rows.
- Compared all 8 original columns.
- Kept the first occurrence.
- Assumption: Identical rows are treated as duplicates.

### 5. Missing Values
- Retained 229,201 records with missing Customer ID.
- Mapped missing Customer IDs to Unknown Customer
  during data modeling.
- No missing Descriptions remain after cleaning.

### 6. Cancellations
- Identified cancellations using Invoice prefix "C".
- Created IsCancelled (True/False).
- Preserved cancellations for Net Sales analysis.

## Final Results

| Category | Records |
|---|---:|
| Original Records | 1,067,371 |
| Excluded Non-Sales | 6,208 |
| Removed Duplicates | 34,147 |
| Clean Records | 1,027,016 |

**Validation:** All original records accounted for.