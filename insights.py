"""Automatically generated text insights."""

from utils import TOP_N, MAX_GROUPS, MIN_GROUPS, get_categorical_columns, get_numeric_columns, get_id_like_columns


def top_bottom_performers(df, group_col, value_col, n=TOP_N, agg="sum"):
    """Return a markdown string with the n highest and lowest groups by aggregation."""
    totals = df.groupby(group_col)[value_col].agg(agg)
    highest = totals.nlargest(n)
    top = ", ".join(f"{name} ({value:,.1f})" for name, value in highest.items())
    answer = f"**Top {group_col} by {value_col} ({agg}):** {top}"

    # With n or fewer groups, the bottom list would just repeat the top list
    if len(totals) > n:
        lowest = totals.nsmallest(n)
        bottom = ", ".join(f"{name} ({value:,.1f})" for name, value in lowest.items())
        answer += f"  \n**Bottom {group_col} by {value_col} ({agg}):** {bottom}"
    return answer


def detect_outliers(df, column):
    """Return a markdown string describing values outside 1.5 * IQR."""
    q1, q3 = df[column].quantile([0.25, 0.75])
    fence_distance = (q3 - q1) * 1.5
    upper = q3 + fence_distance
    lower = q1 - fence_distance
    n_high = (df[column] > upper).sum()
    n_low = (df[column] < lower).sum()

    if n_high == 0 and n_low == 0:
        return f"**{column}:** no unusual values"

    parts = []
    if n_high > 0:
        parts.append(f"{n_high:,} unusually high (above {upper:,.1f}, max {df[column].max():,.1f})")
    if n_low > 0:
        parts.append(f"{n_low:,} unusually low (below {lower:,.1f}, min {df[column].min():,.1f})")
    return f"**{column}:** " + " and ".join(parts)


def generate_insights(df, columns=None, agg="sum"):
    """Combine all insights into one markdown string for the Insights tab."""
    if df.empty:
        return "No rows to analyze. Try loosening the filters."
    outliers = []
    performance = []
    id_columns = get_id_like_columns(df)
    numeric = get_numeric_columns(df)
    categoric = get_categorical_columns(df)
    for value_col in numeric:
        if value_col in id_columns or (columns and value_col not in columns): 
            continue
        outliers.append(detect_outliers(df, value_col))
        for category_col in categoric:
            if df[category_col].nunique() > MAX_GROUPS or df[category_col].nunique() < MIN_GROUPS or (columns and category_col not in columns):
                continue
            performance.append(top_bottom_performers(df, category_col, value_col, agg=agg))

    if not performance and not outliers:
        return "No numeric columns to analyze."
    answer = "### Top & bottom performers\n\n" + "\n\n".join(performance) if performance else ""
    answer += "\n\n### Unusual values\n\n" + "\n\n".join(outliers) if outliers else ""
    return answer
