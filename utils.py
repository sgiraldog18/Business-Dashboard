"""Constants and small helper functions shared across the app."""

# --- Constants (README asks for no hardcoded values) ---
SUPPORTED_EXTENSIONS = (".csv", ".xlsx", ".xls")
PREVIEW_ROWS = 10
AGGREGATIONS = ["sum", "mean", "count", "median"]
TOP_N = 5
FIGURE_SIZE = (10, 6)
MAX_GROUPS = 20
MIN_GROUPS = 2
SUPERSTORE_PATH = "data/superstore.csv"


def get_numeric_columns(df):
    """Return the names of the numeric columns in df."""
    return df.select_dtypes(include="number").columns.tolist()
    


def get_categorical_columns(df):
    """Return the names of the text/category columns in df."""
    return df.select_dtypes(include=["object", "string", "category"]).columns.tolist()


def get_date_columns(df):
    """Return the names of the datetime columns in df."""
    return df.select_dtypes(include="datetime").columns.tolist()


def get_id_like_columns(df):
    """Return integer columns where every value is unique (row numbers, IDs).

    Only used to pick sensible defaults: these columns are skipped in
    analysis but never removed from the data. Float columns are never
    included, because real measurements (prices, sales) are often all unique.
    """
    return [col for col in df.select_dtypes(include="integer").columns
            if df[col].nunique() == len(df)]
