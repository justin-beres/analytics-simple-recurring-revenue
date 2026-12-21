# src/gui/streamlit/utils_chart.py

import altair as alt

from typing import Final, Literal, TypeVar

CHART_HEIGHT: Final[int] = 350
CHART_LABEL_FONT_SIZE: Final[int] = 12
CHART_TITLE_FONT_SIZE: Final[int] = 14

COLOR_EBITDA: Final[str] = "#2563EB"
COLOR_GROSS_PROFIT: Final[str] = "#87CEFA"
COLOR_SGA: Final[str] = "#C53948"
COLOR_BREAK_EVEN: Final[str] = "#C53948"

ChartType = TypeVar(
    "ChartType",
    alt.Chart,
    alt.LayerChart,
)


def format_chart(
        chart: ChartType,
        label_font_size: int = CHART_LABEL_FONT_SIZE,
        title_font_size: int = CHART_TITLE_FONT_SIZE,
        height: int = CHART_HEIGHT,
) -> ChartType:
    return (
        chart
        .properties(height=height)
        .configure_axis(
            labelFontSize=label_font_size,
            labelPadding=8,
            titleFontSize=title_font_size,
            titleFontWeight="normal",
            titlePadding=15,
        )
        .configure_legend(
            labelFontSize=label_font_size,
            titleFontSize=title_font_size,
        )
    )
