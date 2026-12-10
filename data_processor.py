"""Loading, cleaning, profiling and filtering data with pandas."""

import pandas as pd

from utils import SUPPORTED_EXTENSIONS, PREVIEW_ROWS, get_numeric_columns, get_categorical_columns, get_date_columns


def load_data(file_path):
    """Read a CSV or Excel file into a DataFrame.

    Raises ValueError with a readable message if the file type is not
    supported or the file cannot be parsed.
    """
    path_str = str(file_path).lower()

    if not path_str.endswith(SUPPORTED_EXTENSIONS):
        raise ValueError(
            f"Unsupported file type. Accepted formats: {SUPPORTED_EXTENSIONS}"
        )

    try: 
        if path_str.endswith(".csv"):
            try:
                df = pd.read_csv(file_path)
            except UnicodeDecodeError:
                df = pd.read_csv(file_path, encoding="latin-1")
        else:
            df = pd.read_excel(file_path)
    except Exception as exc:
        raise ValueError(f"Could not parse file '{file_path}': {exc}") from exc

    if df.empty:
        raise ValueError(f"File '{file_path}' is empty.")

    return df


def clean_data(df):
    """Basic cleaning: strip column names, parse date-like columns, drop empty rows."""
    clean_df = df.copy()
    clean_df.columns = clean_df.columns.str.strip()

    for col in get_categorical_columns(clean_df):
        if "date" in col.lower():
            clean_df[col] = pd.to_datetime(clean_df[col], errors="coerce", dayfirst=True, format="mixed")

    clean_df = clean_df.dropna(how="all")

    return clean_df


def get_dataset_info(df):
    """Return a small DataFrame with each column's dtype and non-null count."""
    return pd.DataFrame({
        "dtype": df.dtypes,
        "non_null_count": df.count(),
    })


def get_numeric_summary(df):
    """Mean, median, std, min, max and quartiles for numeric columns."""
    return df[get_numeric_columns(df)].describe().rename(index={"50%": "median"})


def get_categorical_summary(df):
    """Unique count, mode and top value counts for categorical columns."""
    cat_df = df[get_categorical_columns(df)]
    if cat_df.empty:
        return pd.DataFrame()
    mode =cat_df.mode().iloc[0]
    top_count = pd.Series({col: (cat_df[col] == mode[col]).sum() for col in cat_df.columns})
    return pd.DataFrame({
        "unique": cat_df.nunique(),
        "mode": mode,
        "top_count": top_count
    })
    


def get_missing_report(df):
    """Missing value count and percent per column."""
    return pd.DataFrame({
        "missing": df.isna().sum(),
        "percent": (df.isna().mean() * 100).round(1),
    })
    


def filter_data(df, numeric_filters=None, category_filters=None, date_range=None):
    """Return the rows of df that pass every filter.

    numeric_filters:  {"column": (min, max)}
    category_filters: {"column": ["allowed", "values"]}
    date_range:       ("column", start, end), dates typed as YYYY-MM-DD
    Empty values (None or "") mean "no limit".
    """
    mask = pd.Series(True, index=df.index)
    if numeric_filters:
        for col, (lo, hi) in numeric_filters.items():
            if col not in df.columns:
                continue
            if lo is not None:
                mask &= df[col] >= lo
            if hi is not None:
                mask &= df[col] <= hi

    if category_filters:
        for col, values in category_filters.items():
            if col not in df.columns:
                continue
            mask &= df[col].isin(values)

    if date_range:
        col, start, end = date_range
        if col in df.columns:
            try:
                if start:
                    mask &= df[col] >= pd.to_datetime(start)
                if end:
                    mask &= df[col] <= pd.to_datetime(end)
            except: 
                raise ValueError("dates could not be turned into datetime format")
    return df.loc[mask]


def main():
    path = "data/superstore.csv"

    df = load_data(path)
    df = clean_data(df)
    print(filter_data(df, 
                      numeric_filters={"Row ID": (1, 300)},
                      category_filters={"Customer Name": ["Claire Gute", "Darrin Van Huff"]},
                      date_range=("Order Date", "2013-07-01", None)))


if __name__ == "__main__":
    main()