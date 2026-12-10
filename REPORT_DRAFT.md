# Business Intelligence Dashboard — Technical Report

**Name:** Santiago Giraldo · **Course:** CS5130 · **Date:** December 10, 2026
**Repository:** [GitHub link] · **Live app:** [Hugging Face Spaces link]

> **How to use this draft.** Text in `[brackets]` or marked **[YOU]** needs your input.
> Notes marked ✏️ are suggestions; delete them before you export.
> Target: 5–6 pages as PDF, named `LastName_FirstName_Report.pdf`.
> The facts below (row counts, numbers, function names) come from your code and data, so they are accurate.

---

## 1. Executive Summary

This project is a business dashboard that allows non-programmers to intuitively explore a business dataset. 
The user uploads a CSV or Excel file and immediately gets a data profile, interactive filters, four chart types 
and automatically generated insights, with no code to write.

Key features:

- **Upload and validation:** CSV, XLSX and XLS files; clear error messages for unsupported or empty files; automatic handling of non-UTF-8 files.
- **Profiling:** numeric and categorical summaries, a missing-value report and a correlation heatmap.
- **Filtering:** numeric range, category multiselect and date range; the row count updates as filters change.
- **Visualizations:** time series, distribution, category comparison and scatter plot, time and category are aggregated with the user selected operation sum / mean / count / median.
- **Insights:** top and bottom performers per category and unusual values (outliers).
- **Export:** filtered data as CSV and the current chart as PNG.

The dashboard is not tied to one dataset. It detects column types at runtime, so it works with
any type of data including both included samples: Superstore retail sales (9,994 orders, 21 columns) and Seattle weather
(1,461 days, 6 columns). The chart system uses the **Strategy Pattern**, so a new chart type can
be added without changing the rest of the app.

---

## 2. Problem Statement & Use Case

**The problem.** Small businesses collect plenty of data (sales exports, inventory sheets,
order logs) but usually lack an analyst to make sense of it. Answering simple questions such as
"Which region sells most?", "Are sales growing?" or "Which products lose money?" typically means
building pivot tables by hand in Excel or learning to code. Both are slow and error-prone, and
the results are hard to repeat on next month's file.

**The solution.** A browser-based tool where you upload a file and the questions above are
answered within a few clicks. Every view updates when the data or filters change, so the same
analysis can be re-run on a new export in seconds.

**Target users.**

- **Store or regional managers:** check sales and profit by region, category or period without asking an analyst.
- **Small-business owners:** spot unprofitable products and unusual orders.
- **Analysts:** use it as a first-pass exploration tool before deeper work.

**Example use case (Superstore data).** A regional manager wants to know where the company
loses money. Using the dashboard:

1. They open the Insights tab with Profit selected, which reports 604 orders with unusually large losses (as low as −$6,600).
2. They draw a Category chart of Profit by Sub-Category. Tables (−$17,725) and Bookcases (−$3,473) are the only clear money-losers.
3. The correlation heatmap shows Discount is negatively correlated with Profit (−0.22), which suggests heavy discounting is driving the losses.
4. They filter the Sub-Category to only Tables and Bookcases and plot a scatter of Profit with Discount and find most of losses come from discounts above 0.2

The answer took under 5 minute, with no spreadsheet work.

---

## 3. System Architecture & Design

### 3.1 Module structure

The code is split by responsibility. Each module does one job, and only `app.py` knows about Gradio.

| File | Responsibility |
|---|---|
| `app.py` | Gradio layout (5 tabs), callbacks, wiring events to functions |
| `data_processor.py` | Loading, cleaning, profiling and filtering with pandas |
| `visualizations.py` | The `ChartStrategy` classes and the correlation heatmap |
| `insights.py` | Top/bottom performers and outlier detection |
| `utils.py` | Constants and column-type helpers shared by all modules |

Because the data, chart and insight modules don't import Gradio, each can be tested on its
own with a plain `python data_processor.py` (each has a `main()` test function).

### 3.2 Architecture and data flow

✏️ *Redraw this as a real diagram (draw.io, PowerPoint or Excalidraw) and paste it in as an image. The rubric asks for an "architecture diagram".*

```
                 ┌──────────────┐
  CSV / Excel ──▶│  load_data   │──▶ clean_data ──▶ df_state (full data)
                 └──────────────┘                        │
                                                         ├──▶ Statistics tab
                                                         │     (summaries, missing, heatmap)
                                                         ▼
                                                   filter_data
                                                         │
                                                         ▼
                                                 filtered_state
                                                    │        │
                                     Visualizations tab    Insights tab
                                     (CHART_STRATEGIES)    (generate_insights)
                                          │                     │
                                     chart.png            filtered_data.csv
```

The app keeps two copies of the data in `gr.State`: the full dataset and the filtered dataset.

- The **Statistics** tab always profiles the full file.
- **Visualizations** and **Insights** read the filtered copy, so every chart and insight reflects the filters currently applied.

This separation also means clearing filters never requires reloading the file.

When a file is uploaded, a chain of events runs: load the data, fill every dropdown with the
right columns, compute statistics, then set up the chart axes. The same chain runs when the
page first opens, so the Superstore sample is already loaded and the dashboard is never empty.

### 3.3 Strategy Pattern

**The problem it solves.** Each chart type needs different pandas work before plotting. A time
series must be resampled by month, a category chart must be grouped, and a histogram needs no
aggregation. Without a pattern, this becomes one large `if chart_type == ... elif ...`
function that grows with every new chart.

**Implementation.** An abstract base class defines the interface, and each chart is a class
that implements it:

```python
class ChartStrategy(ABC):
    @abstractmethod
    def plot(self, df, x, y, agg):
        """Return a matplotlib Figure."""

class TimeSeriesChart(ChartStrategy):     # resample("ME") by month, then line plot
class DistributionChart(ChartStrategy):   # seaborn histogram of one column
class CategoryChart(ChartStrategy):       # groupby + aggregation, horizontal bars
class ScatterChart(ChartStrategy):        # two numeric columns, alpha=0.4

CHART_STRATEGIES = {
    "Time Series": TimeSeriesChart(),
    "Distribution": DistributionChart(),
    "Category": CategoryChart(),
    "Scatter": ScatterChart(),
}
```

The app never needs to know which chart it is drawing. The whole drawing step in `app.py` is one line:

```python
fig = CHART_STRATEGIES[chart_type].plot(df, x, y, agg)
```

**Benefits.**

- **Open/closed:** adding a chart type (for example a pie chart) means writing one new class and adding one entry to the dictionary. `app.py` does not change, because the chart-type dropdown is built from the dictionary keys.
- **Single responsibility:** each class contains only the logic for its own chart, so a bug in the time-series resampling cannot break the scatter plot.
- **Testability:** each strategy can be called directly with a DataFrame, without the UI. That is how `visualizations.py`'s `main()` tests all four.

**Design decision: why ABC?** `@abstractmethod` makes Python refuse to create a strategy that
forgot to implement `plot()`. The mistake shows up immediately instead of when a user clicks Draw.

---

## 4. Data Processing with pandas

### 4.1 Loading and validation (`load_data`)

- The file extension is checked against `SUPPORTED_EXTENSIONS` (`.csv`, `.xlsx`, `.xls`). Anything else raises a `ValueError` with a readable message, which the app shows in the status box instead of crashing.
- **Encoding:** `pd.read_csv` is tried with UTF-8 first. If it raises `UnicodeDecodeError`, the file is re-read with `encoding="latin-1"`. The Superstore file needs this, because it contains characters saved in an older Windows encoding. Trying UTF-8 first keeps accented characters correct in files that *are* UTF-8.
- An empty file is rejected with its own message.

### 4.2 Cleaning (`clean_data`)

- `df.columns.str.strip()` removes stray spaces from headers, which are common in Excel exports.
- **Date detection:** only *text* columns whose name contains "date" are converted, using `pd.to_datetime(errors="coerce", dayfirst=True, format="mixed")`.
  - `errors="coerce"` turns unparseable values into `NaT` instead of crashing.
  - `dayfirst=True` is needed because Superstore stores dates as day-month-year (`09-11-2013`).
  - Restricting conversion to text columns prevents a numeric column with "date" in its name from being misread as 1970 timestamps.
- `dropna(how="all")` removes fully empty rows (often left at the bottom of exported spreadsheets) but keeps rows that are only partially missing, so no real data is lost.

### 4.3 Profiling

| Function | pandas operation | Output |
|---|---|---|
| `get_dataset_info` | `df.dtypes`, `df.count()` | Type and non-null count per column |
| `get_numeric_summary` | `describe()`, "50%" renamed to "median" | Mean, median, std, min/max, quartiles |
| `get_categorical_summary` | `nunique()`, `mode()`, count of rows equal to the mode | Unique values, most frequent value and its count |
| `get_missing_report` | `isna().sum()`, `isna().mean() * 100` | Missing count and percent per column |
| `correlation_heatmap` | `df[cols].corr()` | Seaborn heatmap, centered at 0 |

### 4.4 Filtering (`filter_data`)

Filtering uses **boolean masks**. Each filter produces a True/False Series, and the masks are
combined with `&`:

- Numeric: `df[col].between(lo, hi)`
- Categorical: `df[col].isin(selected_values)`
- Date: `(df[col] >= start) & (df[col] <= end)`

The function always returns a new DataFrame and never changes the original, which is why
the full data in `df_state` stays intact.

### 4.5 Aggregation for charts and insights

- **Time series:** `df.set_index(date_col)[y].resample("ME").agg(agg)` groups rows into calendar months and applies the chosen aggregation. `resample` requires a datetime index, which is why `set_index` comes first.
- **Category and performers:** `df.groupby(col)[y].agg(agg)`, then `nlargest(n)` / `nsmallest(n)`.
- **Outliers (IQR method):** a value is flagged if it is below Q1 − 1.5·IQR or above Q3 + 1.5·IQR. This method does not assume the data is normally distributed, which suits skewed sales data.

### 4.6 Handling unknown datasets and edge cases

The main design challenge was making the dashboard work on **any** file, not just Superstore.

| Situation | How it is handled |
|---|---|
| Unknown columns | Column types are detected at runtime (`select_dtypes`). In pandas 3, text columns have the new `str` dtype, so the helpers include `"object"`, `"string"` and `"category"`. |
| ID columns (e.g. `Row ID`) | Integer columns where every value is unique are **skipped by default, never deleted**. The user can re-add them through the column pickers. A design rule I kept throughout: *the app never removes user data, it only chooses sensible defaults.* |
| Columns with too many categories (e.g. customer names) | Only columns with between 2 and 20 unique values (`MIN_GROUPS`/`MAX_GROUPS`) are offered for grouping, so charts stay readable. |
| Filters that remove every row | The count shows "0 rows" with a hint to widen the filters; charts and insights return a message instead of failing. |
| Min greater than max, invalid dates | Checked before filtering, with an explicit error message. |
| Empty date box | Treated as "no limit" rather than "no rows". |
| Dataset without text columns | The categorical summary returns an empty table instead of raising an `IndexError`. |
| Any unexpected error | Every callback wraps its work in `try/except` and returns a readable message to the status box. |

✏️ *Suggestion: this table is strong evidence for the "edge case handling" rubric line. Keep it.*

---

## 5. Visualization Strategy

| Chart | Question it answers | Why this chart type |
|---|---|---|
| **Time series** (line) | "How does Sales change over time?" | Lines show trend and seasonality. Monthly resampling turns about 10,000 noisy daily orders into 48 readable points. |
| **Distribution** (histogram) | "What does a typical order look like?" | Shows skew and outliers at a glance. Superstore sales are heavily right-skewed: most orders are small, with a few above $20,000. |
| **Category** (horizontal bar) | "Which region or category performs best?" | Bars are the easiest way to compare amounts. Horizontal bars keep long labels readable. Sorted so the top value is at the top. |
| **Scatter** | "Are two measures related?" | Shows the relationship between two numeric columns. `alpha=0.4` makes dense areas visible where thousands of points overlap. |
| **Correlation heatmap** | "Which measures move together?" | Summarizes every pair of columns in one view. Centered at 0 with a diverging color map, so positive and negative relationships stand out. |

**User control.**

- Each chart uses the **filtered** data.
- The aggregation dropdown (sum / mean / count / median) applies to time series and category charts. Different questions need different aggregations: total revenue needs *sum*, but summing temperatures is meaningless, so the weather dataset needs *mean*.
- Axis dropdowns only offer columns that make sense for the selected chart, for example only date columns for the time series x-axis.

**How the charts communicate insights.** Every chart has a title generated from its
inputs (for example "Sales by Region (sum)") and labeled axes, so it can be exported as PNG and
pasted into a report without editing. Category bars are sorted, so the leader is always on top.

✏️ *Add 2 screenshots here (about 1/3 page each): the Category chart of Profit by Sub-Category, and the Time Series of Sales. Screenshots make this section much stronger.*

**Example insights from the sample data.**

- Sales grew every year after 2012, from $470K in 2012 to $734K in 2014.
- The West region leads both sales ($725K) and profit ($108K). Central has the lowest profit ($40K) despite having more sales than the South.
- Furniture sells almost as much as Technology ($742K vs $836K) but makes only $18K profit, compared with $145K for Technology.
- On the weather dataset, "sun" days average 19.9 °C maximum temperature versus 5.6 °C for "snow" days. This shows the same code produces sensible results on a completely different domain.

---

## 6. AI Tools Usage

✏️ *This section is graded on honesty and specificity. I wrote it from what happened in our sessions. Read it carefully, then adjust anything you remember differently and add any other tools you used (Copilot, ChatGPT and so on).*

I used **Claude (Claude Code, in the Claude desktop app)** as a pair programmer throughout the project.

**What AI generated.**

- **Planning:** helped me understand the assignment requirements, choose the Strategy Pattern for charts, and plan the build order (data → charts → insights → UI).
- **Initial project skeleton:** file structure, `utils.py` constants and helpers, and function stubs with docstrings for me to fill in.
- **Gradio interface:** a template for `app.py` with each callback described step by step. After I wrote a first version, Claude finished the remaining callbacks and event wiring. Gradio was new to me, so Claude also wrote a small standalone example app showing each Gradio pattern (state, dropdown refresh, chained events), which I used to learn the library.
- **Targeted fixes I requested:**
  - the encoding fallback;
  - parsing ISO dates without `dayfirst`;
  - the empty categorical summary;
  - the `correlation_heatmap` column parameter;
  - the `get_id_like_columns` helper;
  - typos in `insights.py`.

**What I wrote.**

- **[YOU: confirm]** The core logic in `data_processor.py`, the four `ChartStrategy` classes in `visualizations.py`, and the functions in `insights.py`.
- I wrote these myself and used Claude to review them. When it found a bug, I asked it to explain the cause and then fixed most of them myself. Examples:
  - a time series that returned the `plt` module instead of a figure;
  - calling `resample` without first setting a datetime index;
  - swapped bar-chart labels;
  - `.tolist()` losing the group names in the performers list.

**Design decisions where I disagreed with the AI.** Claude's first suggestion for excluding ID
columns was specific to the Superstore data (dropping `Row ID` and `Postal Code` by name). I
objected that this would not generalize, and that removing every all-unique column could
delete meaningful data. We changed the design to *skip by default, never delete*, using a
generic rule (integer columns where every value is unique) and letting the user override it.

**How I validated AI-generated code.**

- **Tested functions directly:** I ran each module's `main()` function on both datasets, independent of the UI.
- **Checked numbers by hand:** I compared results against pandas in a notebook (`sandbox.ipynb`), for example checking that region totals match `df.groupby("Region")["Sales"].sum()`.
- **Tested edge cases deliberately:** empty filters, min greater than max, invalid dates, and unsupported file types.
- **Tested the full app in a browser:** I clicked through every tab with both datasets.
- **Made sure I understood the code:** I asked for explanations of unfamiliar calls (`resample`, `format="mixed"`, `gr.State`, `.then()`) before keeping them.

---

## 7. Testing & Future Enhancements

### Testing

1. **Unit-level:**
   - Each backend module has a `main()` that runs its functions on the Superstore data.
   - The visualization test runs each chart in its own `try/except`, so one failure doesn't hide the others.
2. **Callback-level:** every `app.py` callback was called directly with both datasets, checking the number and type of return values (for example, that all four charts return a matplotlib Figure and save a PNG).
3. **Edge cases tested:**

   | Test | Result |
   |---|---|
   | Unsupported file (`README.md`) | Clear error message |
   | No filters | All 9,994 rows |
   | Sales $100–$500 + West + from 2014-01-01 | 321 rows |
   | Min > max | Error message, no crash |
   | Invalid date | Error message, no crash |
   | All categories deselected | 0 rows, with a hint |

4. **End-to-end:** manual browser testing of all five tabs.
   - Removing the West region updated the count from 9,994 to 6,791 rows in real time.
   - The charts and insights then reflected only the three remaining regions.
5. **Cross-domain:** the full pipeline was run on the Seattle weather data to confirm nothing was hard-coded for retail.

### Known limitations

- **Number-coded columns:** `Postal Code` is stored as a number, so it is treated as a measure. There is no reliable generic way to tell that a numeric column is really a code. The user can deselect it in the column pickers.
- **Fixed time grouping:** the time series always groups by month.
- **One filter per type:** only one numeric, one categorical and one date filter can be active at a time.

### Future enhancements

- **More time grains:** a choice of weekly, monthly or quarterly grouping for time series.
- **More filters:** several filters of each type at once.
- **Interactive charts:** Plotly charts with hover tooltips and zoom.
- **More strategies:** pie and box-plot charts. Thanks to the Strategy Pattern, each is a single new class.
- **Better column detection:** using column names (`id`, `code`, `zip`) as an extra hint for ID-like columns.
- **Downloadable report:** a PDF combining the statistics, charts and insights.

---

## 8. Gradio Application Link

**Live app:** [https://huggingface.co/spaces/USERNAME/SPACE-NAME]
**Source code:** [GitHub repository link]

---

<!--
CHECKLIST BEFORE EXPORTING (delete this block)
[ ] Fill in name, links, [YOU] parts
[ ] Replace ASCII diagram with a real diagram image
[ ] Add 2–3 screenshots (dashboard overview, a chart, insights tab)
[ ] Delete all ✏️ notes and the "How to use this draft" box
[ ] Check length: 5–6 pages (cut section 4 tables first if too long; add screenshots if too short)
[ ] Export to PDF as LastName_FirstName_Report.pdf
-->
