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


# Member 2 - Medal analysis datasets

MEDALS_DIR = ROOT_DIR / "data" / "processed"


@st.cache_data
def load_medal_awards() -> pd.DataFrame:
    return pd.read_csv(MEDALS_DIR / "medal_awards.csv")


@st.cache_data
def load_country_medals() -> pd.DataFrame:
    return pd.read_csv(MEDALS_DIR / "country_medals_adjusted.csv")


@st.cache_data
def load_country_medals_since_2000() -> pd.DataFrame:
    return pd.read_csv(
        MEDALS_DIR / "country_medals_adjusted_since_2000.csv"
    )


@st.cache_data
def load_hosting_comparison() -> pd.DataFrame:
    return pd.read_csv(MEDALS_DIR / "hosting_comparison.csv")


@st.cache_data
def load_gender_medals() -> pd.DataFrame:
    return pd.read_csv(MEDALS_DIR / "gender_medals.csv")


@st.cache_data
def load_gender_yearly() -> pd.DataFrame:
    return pd.read_csv(MEDALS_DIR / "gender_yearly.csv")
