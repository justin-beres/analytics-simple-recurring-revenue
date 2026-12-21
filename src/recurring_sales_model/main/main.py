# src/main/main.py

"""
Streamlit entry point:
python -m streamlit run src/recurring_sales_model/main/main.py
"""

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.recurring_sales_model.gui.streamlit.app import (
    run_app
)


def main():
    run_app()


if __name__ == '__main__':
    main()
