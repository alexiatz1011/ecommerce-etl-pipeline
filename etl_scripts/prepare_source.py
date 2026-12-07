import pandas as pd

def prepare_source(excel_path, csv_path):

    sheets = pd.read_excel(excel_path, sheet_name=None)

    df_combined = pd.concat(sheets.values(), ignore_index=True)

    df_combined.to_csv(csv_path, index=False)

    return df_combined