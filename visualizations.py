"""Chart creation using the Strategy Pattern.

Every chart type is a "strategy": a class with the same plot() method.
The app only needs to pick a strategy by name and call plot(), so adding a
new chart never requires changing the app code.
"""

from abc import ABC, abstractmethod

import matplotlib.pyplot as plt
import seaborn as sns

from utils import FIGURE_SIZE, get_numeric_columns, get_id_like_columns


class ChartStrategy(ABC):
    """Interface every chart must follow."""

    @abstractmethod
    def plot(self, df, x, y=None, agg="sum"):
        """Draw the chart and return a matplotlib Figure."""


class TimeSeriesChart(ChartStrategy):
    """Line chart of y aggregated over a date column x."""

    def plot(self, df, x, y=None, agg="sum"):
        series = df.set_index(x)[y].resample("ME").agg(agg)
        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        series.plot(ax=ax)

        ax.set_xlabel(x, fontsize=12)
        ax.set_ylabel(y, fontsize=12)
        ax.set_title(f'{y} over monthly {x} ({agg})', fontsize=14, fontweight='bold')
        ax.grid(True)
        plt.tight_layout()
        return fig


class DistributionChart(ChartStrategy):
    """Histogram of a numeric column x."""

    def plot(self, df, x, y=None, agg="sum"):
        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        sns.histplot(data=df,
                    x=x,
                    ax=ax)
        ax.grid(True)
        ax.set_xlabel(x, fontsize=12)
        ax.set_ylabel(f"Count", fontsize=12)
        ax.set_title(f'Distribution of {x}', fontsize=14, fontweight='bold')

        plt.tight_layout()
        return fig


class CategoryChart(ChartStrategy):
    """Bar chart of y aggregated per category x."""

    def plot(self, df, x, y=None, agg="sum"):
        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        df.groupby(x)[y].agg(agg).sort_values().plot.barh(ax=ax)
        ax.grid(True)
        ax.set_xlabel(y, fontsize=12)
        ax.set_ylabel(x, fontsize=12)
        ax.set_title(f'{y} by {x} ({agg})', fontsize=14, fontweight='bold')

        plt.tight_layout()
        return fig

class ScatterChart(ChartStrategy):
    """Scatter plot of two numeric columns."""

    def plot(self, df, x, y=None, agg="sum"):
        fig, ax = plt.subplots(figsize=FIGURE_SIZE)

        sns.scatterplot(data=df, 
                        x=x, 
                        y=y, 
                        alpha=0.4,
                        ax=ax)
        ax.grid(True)
        ax.set_xlabel(x, fontsize=12)
        ax.set_ylabel(y, fontsize=12)
        ax.set_title(f'Scatter of {y} over {x}', fontsize=14, fontweight='bold')

        plt.tight_layout()
        return fig      


# Name shown in the dropdown -> strategy object
CHART_STRATEGIES = {
    "Time Series": TimeSeriesChart(),
    "Distribution": DistributionChart(),
    "Category": CategoryChart(),
    "Scatter": ScatterChart(),
}


def correlation_heatmap(df, columns=None):
    """Heatmap of the correlation matrix of numeric columns (Statistics tab).

    columns: the numeric columns to include (from the app's multiselect).
    If None, uses every numeric column except ID-like ones.
    """
    if columns is None:
        id_cols = get_id_like_columns(df)
        columns = [c for c in get_numeric_columns(df) if c not in id_cols]
    fig, ax = plt.subplots(figsize=FIGURE_SIZE)
    sns.heatmap(df[columns].corr(numeric_only=True),
                annot=True, 
                cmap="coolwarm",
                center=0,
                fmt=".2f",
                ax=ax)
    ax.set_title(f'Correlation Matrix', fontsize=14, fontweight='bold')

    plt.tight_layout()
    return fig


def main():
    """Manual test: draw every chart on a sample dataset.

    Each chart runs inside try/except so one broken chart doesn't stop the rest.
    Uncomment a line once you've written that chart.
    """
    # Imported here, not at the top: only this test needs data_processor
    from data_processor import load_data, clean_data

    df = clean_data(load_data("data/superstore.csv"))

    tests = [
        ("Time series", TimeSeriesChart(), ("Order Date", "Sales", "sum")),
        ("Distribution", DistributionChart(), ("Quantity",)),
        ("Category sum", CategoryChart(), ("Region", "Sales", "sum")),
        ("Category mean", CategoryChart(), ("Category", "Profit", "mean")),
        ("Scatter", ScatterChart(), ("Sales", "Profit")),
    ]

    for name, chart, args in tests:
        try:
            fig = chart.plot(df, *args)
            print(f"{name}: OK, returned {type(fig).__name__}")
        except Exception as exc:
            print(f"{name}: ERROR {type(exc).__name__}: {exc}")

    try:
        correlation_heatmap(df)  # default: all numeric minus ID-like
        correlation_heatmap(df, ["Sales", "Profit", "Discount"])  # user's choice
        print("Heatmap: OK")
    except Exception as exc:
        print(f"Heatmap: ERROR {type(exc).__name__}: {exc}")

    plt.show()


if __name__ == "__main__":
    main()