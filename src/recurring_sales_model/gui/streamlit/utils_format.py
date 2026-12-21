# src/gui/streamlit/utils_format.py

from typing import Final, Literal

import streamlit as st

FAT_SLIDER_KEY = "fat_slider_key"
MODEL_PERIOD_KEY = "model_period"

COL_GAP_SIZE: Final[Literal["medium"]] = "medium"
SGA_SLIDERS_PER_ROW: Final[int] = 3

ICON_INPUTS = ":material/keyboard_tab:"
ICON_RESULTS = ":material/keyboard_tab_rtl:"
ICON_TIME_CONFIG = ":material/calendar_month:"
ICON_MONTHLY_INPUTS = ":material/attach_money:"
ICON_SGA = ":material/payments:"
ICON_ANNUAL_PL = ":material/table:"
ICON_DETAILED_TABLES = ":material/table:"


def format_slider(
        key: str | None = None,
        track_height: int = 24,
        thumb_size: int = 20,
        track_color: str = "#f0f0f0",
        thumb_color: str = "#ffffff",
) -> None:
    selector = (
        f".st-key-{key} [data-testid='stSlider']"
        if key
        else "[data-testid='stSlider']"
    )

    container_height = max(track_height, thumb_size) + 8

    st.markdown(
        f"""
        <style>

        /* Slider label */
        {selector} [data-testid="stWidgetLabel"] p {{
            font-size: 1.2rem !important;
            font-weight: 500 !important;
            /* color: #FF0000 !important;*/
        }}

        /* Slider track container */
        {selector} [role="group"] > [data-rac] {{
            height: {container_height}px !important;
            min-height: {container_height}px !important;
            max-height: {container_height}px !important;

            padding-top: 0 !important;
            padding-bottom: 0 !important;

            box-sizing: border-box !important;
            background: transparent !important;
            position: relative !important;
        }}

        /* Visible slider track */
        {selector} [role="group"] > [data-rac] > div:first-child {{
            height: {track_height}px !important;
            min-height: {track_height}px !important;
            max-height: {track_height}px !important;

            position: absolute !important;
            top: 50% !important;
            left: 0 !important;
            right: 0 !important;
            transform: translateY(-50%) !important;

            padding: 0 !important;
            margin: 0 !important;

            box-sizing: border-box !important;
            background: {track_color} !important;
            background-image: none !important;
            border-radius: 999px !important;
        }}

        /* Slider thumb */
        {selector} [role="group"] > [data-rac] > [data-rac] {{
            height: {thumb_size}px !important;
            width: {thumb_size}px !important;

            min-height: {thumb_size}px !important;
            min-width: {thumb_size}px !important;

            max-height: {thumb_size}px !important;
            max-width: {thumb_size}px !important;

            top: 50% !important;
            box-sizing: border-box !important;

            background: {thumb_color} !important;
            border: 1px solid #dddddd !important;
            border-radius: 50% !important;

            box-shadow:
                0 1px 4px rgba(0, 0, 0, 0.15)
                !important;
        }}

        /* Hide minimum and maximum labels */
        {selector} [data-testid="stSliderTickBar"] {{
            display: none !important;
        }}

        /* Hide native thumb value */
        {selector} [data-testid="stSliderThumbValue"] {{
            display: none !important;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )


def render_styled_slider(
        label: str,
        key: str,
        min_value: int,
        max_value: int,
        default_value: int,
        step: int = 1,
        value_format: str = "{:,}",
        value_color: str = "#C53948",
        value_font_size: float = 1.2,
        value_font_weight: int = 600,
) -> int:
    # Initialize widget state
    if key not in st.session_state:
        st.session_state[key] = default_value

    # Ensure the current value remains within bounds
    current_value = st.session_state[key]

    bounded_value = max(
        min_value,
        min(max_value, current_value),
    )

    if bounded_value != current_value:
        st.session_state[key] = bounded_value

    # Custom slider header
    label_col, value_col = st.columns([3, 2])

    with label_col:
        st.markdown(label)

    with value_col:

        display_value = value_format.format(
            st.session_state[key]
        )

        st.markdown(
            f"""
            <div style="
                text-align: right;
                font-weight: {value_font_weight};
                font-size: {value_font_size}rem;
                color: {value_color};
            ">
                {display_value}
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Render native slider
    return st.slider(
        label=label,
        min_value=min_value,
        max_value=max_value,
        step=step,
        key=key,
        label_visibility="collapsed",
    )


def format_expander(
        key: str | None = None,
        has_border: bool = False,
        border_color: str = "#D0D5DD",
        border_radius: float = 0.5,
        font_size: float = 1.10,
        font_weight: int = 450,
) -> None:

    selector = (
        f".st-key-{key} [data-testid='stExpander']"
        if key
        else "[data-testid='stExpander']"
    )

    border = (
        f"1px solid {border_color}"
        if has_border
        else "none"
    )

    st.html(
        f"""
        <style>
            {selector} details {{
                border: {border};
                border-radius: {border_radius}rem;
            }}

            {selector} summary p {{
                font-size: {font_size}rem;
                font-weight: {font_weight};
            }}
        </style>
        """
    )