from pathlib import Path
from getpass import getpass

from etl_scripts.prepare_source import prepare_source
from etl_scripts.extract import extract_data
from etl_scripts.transform import clean_data, transform_data
from etl_scripts.load_to_postgres import (
    connect_to_postgres,
    create_tables,
    load_data,
    check_table_counts
)


def main():

    # File paths
    project_dir = Path(__file__).resolve().parent

    excel_path = project_dir / "data" / "source" / "online_retail_II.xlsx"
    csv_path = project_dir / "data" / "online_retail.csv"

    # Prepare CSV only if it does not exist
    if not csv_path.exists():
        prepare_source(excel_path, csv_path)

    # Extract
    df = extract_data(csv_path)

    # Clean
    df_clean, df_excluded, df_duplicates = clean_data(df)

    # Transform
    df_transformed = transform_data(df_clean)

    # Validate record counts
    assert len(df) == (
        len(df_clean) + len(df_excluded) + len(df_duplicates)
    ), "Record count mismatch"

    print("Extraction, Cleaning and Transformation completed.")
    print("Transformed records:", len(df_transformed))

    # PostgreSQL connection
    password = getpass("PostgreSQL password: ")

    engine = connect_to_postgres(
        username="postgres",
        password=password,
        host="localhost",
        port=5432,
        database="ecommerce_db"
    )

    # Loading
    create_tables(engine)
    load_data(df_transformed, engine)

    # Validation
    check_table_counts(engine)

    engine.dispose()


if __name__ == "__main__":
    main()