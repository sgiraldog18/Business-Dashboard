"""Gradio Business Intelligence Dashboard: entry point.

Run with:  python app.py   (activate .venv first)

HOW THIS FILE IS ORGANIZED
    1. Callbacks: plain functions, one section per tab. Each docstring says
       what comes in (inputs) and what goes out (outputs, in order).
    2. create_dashboard(): the layout, then the events that connect
       components to callbacks.

DATA FLOW
    file -> on_upload -> df_state (full data) and filtered_state (a copy)
    Statistics tab        reads df_state (always profiles the full file)
    Filter tab            reads df_state, writes filtered_state
    Visualizations tab    reads filtered_state
    Insights tab          reads filtered_state

REMINDERS
    - event(fn, inputs, outputs): inputs -> fn arguments, return values ->
      outputs, SAME ORDER and SAME COUNT.
    - Refill a component by returning a new one: gr.Dropdown(choices=..., value=...)
    - Never let an exception reach the user: try/except, return a message.
"""

import os
import tempfile

import matplotlib
matplotlib.use("Agg") 
import matplotlib.pyplot as plt
import gradio as gr

from utils import (SUPERSTORE_PATH, PREVIEW_ROWS, AGGREGATIONS, MAX_GROUPS,
                   get_numeric_columns, get_categorical_columns,
                   get_date_columns, get_id_like_columns)
from data_processor import (load_data, clean_data, get_dataset_info,
                            get_numeric_summary, get_categorical_summary,
                            get_missing_report, filter_data)
from visualizations import CHART_STRATEGIES, correlation_heatmap
from insights import generate_insights


# ============================================================== helpers

def temp_path(filename):
    """Return a full path for `filename` inside the OS temp folder.

    Used by the CSV and PNG exports, so files don't clutter the project.
    Example: temp_path("chart.png") -> "C:/Users/<you>/AppData/Local/Temp/chart.png"
    """
    return os.path.join(tempfile.gettempdir(), filename)


def non_id_numeric_columns(df):
    """Numeric columns minus ID-like ones: the sensible default for analysis."""
    id_columns = get_id_like_columns(df)
    return [col for col in get_numeric_columns(df) if col not in id_columns]


# ======================================================= Step 1: Upload

def on_upload(file_path):
    """Load an uploaded CSV or Excel file (or the sample data if none).

    Inputs:  file_path from gr.File (None when no file / file removed)
    Outputs: df_state, filtered_state, status Markdown, info table, preview table
    """
    try:
        if file_path is None:
            file_path = SUPERSTORE_PATH
        df = clean_data(load_data(file_path=file_path))
        info = get_dataset_info(df).reset_index(names="column")
        info["dtype"] = info["dtype"].astype(str)  # dtype objects -> readable text
        status = (f"Loaded **{os.path.basename(str(file_path))}**: "
                  f"**{len(df):,}** rows, **{len(df.columns)}** columns.")
        return df, df, status, info, df.head(PREVIEW_ROWS)
    except Exception as e:
        return None, None, f"**Error:** could not load {file_path}. {e}", None, None


def refresh_choices(df):
    """After an upload, refill every column picker with the new file's columns.

    Inputs:  df_state
    Outputs: heatmap columns, filter numeric column, filter category column,
             filter date column, insight columns
    """
    if df is None:
        empty = gr.Dropdown(choices=[], value=None)
        return empty, empty, empty, empty, gr.Dropdown(choices=[], value=[])

    numeric = get_numeric_columns(df)
    default_numeric = non_id_numeric_columns(df)
    # Only categories with few enough values make a usable filter
    categorical = [col for col in get_categorical_columns(df)
                   if df[col].nunique() <= MAX_GROUPS]

    return (gr.Dropdown(choices=numeric, value=default_numeric),
            gr.Dropdown(choices=numeric, value=None),
            gr.Dropdown(choices=categorical, value=None),
            gr.Dropdown(choices=get_date_columns(df), value=None),
            gr.Dropdown(choices=default_numeric + categorical, value=[]))


# =================================================== Step 2: Statistics

def show_statistics(df, heatmap_columns):
    """Compute the profiling tables and the correlation heatmap.

    Inputs:  df_state, heatmap columns multiselect (list of names)
    Outputs: numeric summary, categorical summary, missing report,
             heatmap plot, status Markdown
    """
    if df is None:
        return None, None, None, None, "Load data first."

    num_summary = get_numeric_summary(df).round(2).reset_index(names="statistic")
    cat_summary = get_categorical_summary(df).reset_index(names="column")
    missing = get_missing_report(df).reset_index(names="column")

    if not heatmap_columns or len(heatmap_columns) < 2:
        return num_summary, cat_summary, missing, None, "Pick at least 2 columns to see the correlation heatmap."

    plt.close("all")  # free the previous figures
    heatmap = correlation_heatmap(df, heatmap_columns)
    return num_summary, cat_summary, missing, heatmap, ""


# ============================================== Step 3: Visualizations

def update_axis_choices(df, chart_type):
    """Narrow the x/y pickers to the column types each chart needs.

    Inputs:  filtered_state, chart type Radio
    Outputs: x Dropdown, y Dropdown

        Time Series  -> x: date columns, y: numeric
        Distribution -> x: numeric,      y: not used (hidden)
        Category     -> x: categorical,  y: numeric
        Scatter      -> x: numeric,      y: numeric
    """
    if df is None:
        return gr.Dropdown(choices=[], value=None), gr.Dropdown(choices=[], value=None)

    numeric = non_id_numeric_columns(df)
    categorical = [col for col in get_categorical_columns(df)
                   if df[col].nunique() <= MAX_GROUPS]
    x_choices = {
        "Time Series": get_date_columns(df),
        "Distribution": numeric,
        "Category": categorical,
        "Scatter": numeric,
    }.get(chart_type, [])

    x = gr.Dropdown(choices=x_choices, value=x_choices[0] if x_choices else None)
    if chart_type == "Distribution":
        return x, gr.Dropdown(visible=False, value=None)

    # Scatter: default y to a different column than x
    y_default = numeric[1] if chart_type == "Scatter" and len(numeric) > 1 else (numeric[0] if numeric else None)
    return x, gr.Dropdown(choices=numeric, value=y_default, visible=True)


def draw_chart(df, chart_type, x, y, agg):
    """Draw the chosen chart with the Strategy Pattern and prepare a PNG.

    Inputs:  filtered_state, chart type, x, y, aggregation
    Outputs: plot, PNG DownloadButton (a file path), status Markdown
    """
    if df is None or df.empty:
        return None, None, "No data to plot. Load a file or loosen the filters."
    if not x or (chart_type != "Distribution" and not y):
        return None, None, "Pick the columns to plot."

    strategy = CHART_STRATEGIES[chart_type]  # Strategy Pattern: same call for every chart
    try:
        plt.close("all")  # free the previous figures
        fig = strategy.plot(df, x, y, agg)
        png_path = temp_path("chart.png")
        fig.savefig(png_path, dpi=150, bbox_inches="tight")
    except Exception as e:
        return None, None, f"**Error:** could not draw this chart. {e}"
    return fig, png_path, ""


# ==================================================== Step 4: Insights

def show_insights(df, columns, agg):
    """Generate the text insights for the Insights tab.

    Inputs:  filtered_state, columns multiselect (empty = all), aggregation
    Outputs: insights Markdown
    """
    if df is None:
        return "Load data first."
    try:
        return generate_insights(df, columns or None, agg)
    except Exception as e:
        return f"**Error:** could not generate insights. {e}"


# ====================================================== Step 5: Filter

def update_numeric_range(df, column):
    """When the user picks a numeric column, pre-fill min/max with its range.

    Inputs:  df_state, numeric column Dropdown
    Outputs: min Number, max Number
    """
    if df is None or not column:
        return gr.Number(value=None), gr.Number(value=None)
    return (gr.Number(value=float(df[column].min())),
            gr.Number(value=float(df[column].max())))


def update_category_values(df, column):
    """When the user picks a category column, list its values (all selected).

    Inputs:  df_state, category column Dropdown
    Outputs: values Dropdown (multiselect)
    """
    if df is None or not column:
        return gr.Dropdown(choices=[], value=[])
    values = sorted(df[column].dropna().unique().tolist())
    return gr.Dropdown(choices=values, value=values)


def update_date_range(df, column):
    """When the user picks a date column, pre-fill start/end with its range.

    Inputs:  df_state, date column Dropdown
    Outputs: start DateTime, end DateTime
    """
    if df is None or not column:
        return gr.DateTime(value=None), gr.DateTime(value=None)
    start = df[column].min().strftime("%Y-%m-%d")
    end = df[column].max().strftime("%Y-%m-%d")
    return gr.DateTime(value=start), gr.DateTime(value=end)


def apply_filters(df, num_col, num_min, num_max,
                  cat_col, cat_values, date_col, date_start, date_end):
    """Filter the data and prepare the CSV export.

    Inputs:  df_state and all filter inputs (any of them may be empty)
    Outputs: filtered_state, row count Markdown, filtered preview, CSV path
    """
    if df is None:
        return None, "Load data first.", None, None
    if num_col and num_min is not None and num_max is not None and num_min > num_max:
        return df, "**Error:** the minimum is larger than the maximum.", None, None

    numeric_filters = {num_col: (num_min, num_max)} if num_col else None
    category_filters = {cat_col: cat_values or []} if cat_col else None
    date_range = (date_col, date_start, date_end) if date_col else None

    try:
        filtered = filter_data(df, numeric_filters, category_filters, date_range)
    except ValueError as e:
        return df, f"**Error:** {e}", None, None

    csv_path = temp_path("filtered_data.csv")
    filtered.to_csv(csv_path, index=False)

    message = f"Showing **{len(filtered):,}** of {len(df):,} rows."
    if filtered.empty:
        message += " No rows match: try loosening the filters."
    return filtered, message, filtered.head(PREVIEW_ROWS), csv_path


# =============================================================== layout

def create_dashboard():
    """Build the Gradio layout and connect the events."""
    with gr.Blocks(title="BI Dashboard") as demo:
        gr.Markdown("# Business Intelligence Dashboard\n"
                    "Upload a CSV or Excel file, or explore the sample "
                    "Superstore sales data that loads automatically.")

        df_state = gr.State(value=None)        # full data
        filtered_state = gr.State(value=None)  # data after filters

        # ------------------------------------------------------ tab: upload
        with gr.Tab("Data Upload"):
            file_input = gr.File(label="Upload CSV or Excel",
                                 file_types=[".csv", ".xlsx", ".xls"])
            upload_status = gr.Markdown()
            with gr.Row():
                with gr.Column(scale=1):
                    info_table = gr.Dataframe(label="Columns", interactive=False)
                with gr.Column(scale=3):
                    preview_table = gr.Dataframe(label=f"Preview (first {PREVIEW_ROWS} rows)",
                                                 interactive=False)

        # -------------------------------------------------- tab: statistics
        with gr.Tab("Statistics"):
            stats_status = gr.Markdown()
            numeric_table = gr.Dataframe(label="Numeric columns", interactive=False)
            with gr.Row():
                categorical_table = gr.Dataframe(label="Categorical columns", interactive=False)
                missing_table = gr.Dataframe(label="Missing values", interactive=False)
            heatmap_columns = gr.Dropdown(label="Heatmap columns", multiselect=True)
            heatmap_plot = gr.Plot(label="Correlation heatmap")

        # ------------------------------------------------------ tab: filter
        with gr.Tab("Filter & Explore"):
            gr.Markdown("Pick a column to filter by. Leave a column empty for no filter. "
                        "Charts and insights use the filtered rows.")
            with gr.Row():
                num_col = gr.Dropdown(label="Numeric column")
                num_min = gr.Number(label="Min")
                num_max = gr.Number(label="Max")
            with gr.Row():
                cat_col = gr.Dropdown(label="Category column")
                cat_values = gr.Dropdown(label="Values", multiselect=True)
            with gr.Row():
                date_col = gr.Dropdown(label="Date column")
                date_start = gr.DateTime(label="From", include_time=False, type="string")
                date_end = gr.DateTime(label="To", include_time=False, type="string")
            apply_button = gr.Button("Apply filters", variant="primary")
            row_count = gr.Markdown()
            filtered_table = gr.Dataframe(label=f"Filtered rows (first {PREVIEW_ROWS})",
                                          interactive=False)
            csv_button = gr.DownloadButton("Download filtered CSV")

        # ---------------------------------------------- tab: visualizations
        with gr.Tab("Visualizations"):
            with gr.Row():
                with gr.Column(scale=1):
                    chart_type = gr.Radio(list(CHART_STRATEGIES), value="Category",
                                          label="Chart type")
                    x_col = gr.Dropdown(label="X")
                    y_col = gr.Dropdown(label="Y")
                    chart_agg = gr.Radio(AGGREGATIONS, value="sum", label="Aggregation",
                                         info="Used by Time Series and Category charts")
                    draw_button = gr.Button("Draw", variant="primary")
                    png_button = gr.DownloadButton("Download PNG")
                with gr.Column(scale=3):
                    chart_status = gr.Markdown()
                    chart_plot = gr.Plot(label="Chart")

        # ---------------------------------------------------- tab: insights
        with gr.Tab("Insights"):
            with gr.Row():
                insight_cols = gr.Dropdown(label="Columns (empty = all)", multiselect=True)
                insight_agg = gr.Radio(AGGREGATIONS, value="sum", label="Aggregation")
            insights_button = gr.Button("Generate insights", variant="primary")
            insights_text = gr.Markdown()

        # ---------------------------------------------------------- events
        # Upload (and page load): load data -> refill pickers -> stats -> axis pickers
        upload_outputs = [df_state, filtered_state, upload_status, info_table, preview_table]
        picker_outputs = [heatmap_columns, num_col, cat_col, date_col, insight_cols]
        stats_outputs = [numeric_table, categorical_table, missing_table,
                         heatmap_plot, stats_status]
        for trigger in (file_input.change, demo.load):
            (trigger(on_upload, file_input, upload_outputs)
             .then(refresh_choices, df_state, picker_outputs)
             .then(show_statistics, [df_state, heatmap_columns], stats_outputs)
             .then(update_axis_choices, [filtered_state, chart_type], [x_col, y_col]))

        # Statistics: recompute when the heatmap column choice changes
        heatmap_columns.change(show_statistics, [df_state, heatmap_columns], stats_outputs)

        # Filter: picking a column pre-fills its range / values
        num_col.change(update_numeric_range, [df_state, num_col], [num_min, num_max])
        cat_col.change(update_category_values, [df_state, cat_col], cat_values)
        date_col.change(update_date_range, [df_state, date_col], [date_start, date_end])

        # Filter: real-time updates when any filter changes, plus the button
        filter_inputs = [df_state, num_col, num_min, num_max,
                         cat_col, cat_values, date_col, date_start, date_end]
        filter_outputs = [filtered_state, row_count, filtered_table, csv_button]
        gr.on(triggers=[apply_button.click, num_min.change, num_max.change,
                        cat_values.change, date_start.change, date_end.change],
              fn=apply_filters, inputs=filter_inputs, outputs=filter_outputs)

        # Visualizations
        chart_type.change(update_axis_choices, [filtered_state, chart_type], [x_col, y_col])
        draw_button.click(draw_chart, [filtered_state, chart_type, x_col, y_col, chart_agg],
                          [chart_plot, png_button, chart_status])

        # Insights
        insights_button.click(show_insights, [filtered_state, insight_cols, insight_agg],
                              insights_text)

    return demo


if __name__ == "__main__":
    demo = create_dashboard()
    demo.launch(theme=gr.themes.Soft())
