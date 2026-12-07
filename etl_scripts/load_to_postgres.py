import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


# 1. DATABASE CONNECTION

def connect_to_postgres(username, password, host, port, database):

    db_url = URL.create(
        "postgresql+psycopg2",
        username=username,
        password=password,
        host=host,
        port=port,
        database=database
    )

    engine = create_engine(db_url)

    return engine


# 2. CREATE TABLES

def create_tables(engine):

    with engine.begin() as connection:

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS dim_product (
                product_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                stock_code VARCHAR(50) UNIQUE NOT NULL,
                product_description TEXT
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS dim_customer (
                customer_key INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                customer_id INTEGER UNIQUE,
                customer_status VARCHAR(20)
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS dim_date (
                date_key INTEGER PRIMARY KEY,
                full_date DATE UNIQUE NOT NULL,
                year INTEGER,
                month INTEGER,
                day INTEGER
            )
        """))

        connection.execute(text("""
            CREATE TABLE IF NOT EXISTS fact_sales (
                sales_key BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
                invoice VARCHAR(50),
                product_key INTEGER REFERENCES dim_product(product_key),
                customer_key INTEGER REFERENCES dim_customer(customer_key),
                date_key INTEGER REFERENCES dim_date(date_key),
                quantity INTEGER,
                unit_price NUMERIC(12,2),
                total_amount NUMERIC(14,2),
                is_cancelled BOOLEAN
            )
        """))


# 3. PREPARE PRODUCT DIMENSION

def prepare_dim_product(df):

    dim_product = df[
        ["StockCode", "ProductDescription"]
    ].drop_duplicates().copy()

    dim_product = dim_product.rename(columns={
        "StockCode": "stock_code",
        "ProductDescription": "product_description"
    })

    return dim_product


# 4. PREPARE CUSTOMER DIMENSION

def prepare_dim_customer(df):

    dim_customer = df[["Customer ID"]].drop_duplicates().copy()

    dim_customer["customer_status"] = "Known"

    dim_customer.loc[
        dim_customer["Customer ID"].isna(),
        "customer_status"
    ] = "Unknown"

    dim_customer = dim_customer.rename(columns={
        "Customer ID": "customer_id"
    })

    dim_customer["customer_id"] = (
        dim_customer["customer_id"].astype("Int64")
    )

    return dim_customer


# 5. PREPARE DATE DIMENSION

def prepare_dim_date(df):

    dim_date = pd.DataFrame()

    dim_date["full_date"] = (
        pd.to_datetime(df["InvoiceDate"])
        .dt.normalize()
        .drop_duplicates()
    )

    dim_date["date_key"] = (
        dim_date["full_date"]
        .dt.strftime("%Y%m%d")
        .astype(int)
    )

    dim_date["year"] = dim_date["full_date"].dt.year
    dim_date["month"] = dim_date["full_date"].dt.month
    dim_date["day"] = dim_date["full_date"].dt.day

    return dim_date


# 6. PREPARE FACT SALES

def prepare_fact_sales(df, connection):

    # Product lookup
    product_lookup = pd.read_sql(
        "SELECT product_key, stock_code FROM dim_product",
        connection
    )

    df_sales = df.merge(
        product_lookup,
        left_on="StockCode",
        right_on="stock_code",
        how="left",
        validate="many_to_one"
    )

    # Customer lookup
    customer_lookup = pd.read_sql(
        "SELECT customer_key, customer_id FROM dim_customer",
        connection
    )

    df_sales["Customer ID"] = (
        df_sales["Customer ID"].astype("Int64")
    )

    customer_lookup["customer_id"] = (
        customer_lookup["customer_id"].astype("Int64")
    )

    df_sales = df_sales.merge(
        customer_lookup,
        left_on="Customer ID",
        right_on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Date lookup
    date_lookup = pd.read_sql(
        "SELECT date_key, full_date FROM dim_date",
        connection
    )

    df_sales["InvoiceDate"] = pd.to_datetime(
        df_sales["InvoiceDate"]
    )

    df_sales["full_date"] = (
        df_sales["InvoiceDate"].dt.normalize()
    )

    date_lookup["full_date"] = pd.to_datetime(
        date_lookup["full_date"]
    )

    df_sales = df_sales.merge(
        date_lookup,
        on="full_date",
        how="left",
        validate="many_to_one"
    )

    # Validate foreign keys
    if len(df_sales) != len(df):
        raise ValueError("Sales record count changed during mapping")

    for key in ["product_key", "customer_key", "date_key"]:

        if df_sales[key].isna().any():
            raise ValueError(f"Missing foreign keys: {key}")

    # Prepare fact table columns
    fact_sales = df_sales[[
        "Invoice",
        "product_key",
        "customer_key",
        "date_key",
        "Quantity",
        "Price",
        "TotalAmount",
        "IsCancelled"
    ]].copy()

    fact_sales = fact_sales.rename(columns={
        "Invoice": "invoice",
        "Quantity": "quantity",
        "Price": "unit_price",
        "TotalAmount": "total_amount",
        "IsCancelled": "is_cancelled"
    })

    return fact_sales


# 7. CHECK TABLE COUNTS

def check_table_counts(engine):

    tables = [
        "dim_product",
        "dim_customer",
        "dim_date",
        "fact_sales"
    ]

    with engine.connect() as connection:

        for table in tables:

            result = connection.execute(
                text(f"SELECT COUNT(*) FROM {table}")
            )

            print(f"{table}: {result.scalar()} records")


# 8. FULL REFRESH LOADING

def load_data(df, engine):

    # Prepare dimension DataFrames
    dim_product = prepare_dim_product(df)
    dim_customer = prepare_dim_customer(df)
    dim_date = prepare_dim_date(df)

    # Validate dimension data
    if dim_product["stock_code"].isna().any():
        raise ValueError("Missing StockCodes")

    if dim_product["stock_code"].duplicated().any():
        raise ValueError("Duplicate StockCodes")

    if dim_customer["customer_id"].dropna().duplicated().any():
        raise ValueError("Duplicate Customer IDs")

    if dim_date["date_key"].duplicated().any():
        raise ValueError("Duplicate Date Keys")

    # Refresh all tables in one transaction
    with engine.begin() as connection:

        # Remove previous data
        connection.execute(text("DELETE FROM fact_sales"))
        connection.execute(text("DELETE FROM dim_product"))
        connection.execute(text("DELETE FROM dim_customer"))
        connection.execute(text("DELETE FROM dim_date"))

        # Load dimensions
        dim_product.to_sql(
            name="dim_product",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=10000
        )

        dim_customer.to_sql(
            name="dim_customer",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=10000
        )

        dim_date.to_sql(
            name="dim_date",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=10000
        )

        # Prepare fact sales using the refreshed dimensions
        fact_sales = prepare_fact_sales(df, connection)

        # Load fact sales
        fact_sales.to_sql(
            name="fact_sales",
            con=connection,
            if_exists="append",
            index=False,
            chunksize=10000
        )

        # Validate loaded record count
        result = connection.execute(
            text("SELECT COUNT(*) FROM fact_sales")
        )

        loaded_records = result.scalar()

        if loaded_records != len(df):
            raise ValueError(
                f"Expected {len(df)} records, "
                f"but loaded {loaded_records}"
            )

    print("Data loading completed successfully")
    print(f"Fact sales records: {loaded_records}")