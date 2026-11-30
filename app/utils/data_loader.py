from pathlib import Path

import pandas as pd
import streamlit as st


# Project root directory
ROOT_DIR = Path(__file__).resolve().parents[2]

# Cleaned dataset path
DATA_PATH = ROOT_DIR / "data" / "processed" / "athlete_events_cleaned.csv"


@st.cache_data
def load_data() -> pd.DataFrame:
    """
    Load the cleaned Olympic dataset.

    Returns:
        pd.DataFrame: The cleaned Olympic dataset.
    """

    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at: {DATA_PATH}"
        )

    return pd.read_csv(DATA_PATH)