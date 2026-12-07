import pandas as pd


def clean_data(df):

    df_clean = df.copy()

    # Standardize data types
    df_clean["Customer ID"] = df_clean["Customer ID"].astype("Int64")
    df_clean["InvoiceDate"] = pd.to_datetime(df_clean["InvoiceDate"])

    # Standardize country names
    df_clean["CountryStandardized"] = df_clean["Country"].replace({
        "EIRE": "Ireland",
        "RSA": "South Africa"
    })

    # Exclude non-sales records
    condition = df_clean["Price"] <= 0

    df_excluded = df_clean[condition].copy()
    df_clean = df_clean[condition == False].copy()

    # Remove exact duplicates
    original_columns = [
        "Invoice",
        "StockCode",
        "Description",
        "Quantity",
        "InvoiceDate",
        "Price",
        "Customer ID",
        "Country"
    ]

    df_duplicates = df_clean[
        df_clean.duplicated(subset=original_columns)
    ].copy()

    df_clean = df_clean.drop_duplicates(
        subset=original_columns,
        keep="first"
    ).copy()

    # Identify cancellations
    df_clean["IsCancelled"] = df_clean["Invoice"].str.startswith("C")

    # Exclude inconsistent manual adjustment
    manual_adjustment = df_clean[
        (df_clean["IsCancelled"] == True) &
        (df_clean["Quantity"] > 0)
    ].copy()

    df_excluded = pd.concat([
        df_excluded,
        manual_adjustment
    ])

    df_clean = df_clean.drop(manual_adjustment.index).copy()

    return df_clean, df_excluded, df_duplicates


def transform_data(df_clean):

    df = df_clean.copy()

    # Calculate transaction amount
    df["TotalAmount"] = df["Quantity"] * df["Price"]

    # Classify transactions
    df["TransactionType"] = df["IsCancelled"].map({
        True: "Cancellation",
        False: "Sale"
    })

    # Standardize product descriptions
    product_mapping = (
        df.groupby("StockCode")["Description"]
        .agg(lambda x: x.mode().iloc[0])
    )

    df["ProductDescription"] = df["StockCode"].map(product_mapping)

    # Extract date components
    df["Year"] = df["InvoiceDate"].dt.year
    df["Month"] = df["InvoiceDate"].dt.month
    df["Day"] = df["InvoiceDate"].dt.day

    return df