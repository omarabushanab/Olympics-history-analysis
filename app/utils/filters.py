import pandas as pd
import streamlit as st


def apply_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Display dashboard filters in the sidebar.

    Returns:
        filtered_df: DataFrame with all filters applied.
        gender_analysis_df: DataFrame with Year, Season, and Sport
                            filters applied, excluding Gender.
    """

    filtered_df = df.copy()

    st.sidebar.header("Dashboard Filters")

    # 1. Year range
    min_year = int(df["Year"].min())
    max_year = int(df["Year"].max())

    selected_years = st.sidebar.slider(
        "Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year)
    )

    filtered_df = filtered_df[
        filtered_df["Year"].between(*selected_years)
    ]

    # 2. Season
    seasons = sorted(df["Season"].dropna().unique())

    selected_seasons = st.sidebar.multiselect(
        "Season",
        options=seasons,
        default=seasons
    )

    filtered_df = filtered_df[
        filtered_df["Season"].isin(selected_seasons)
    ]

    # 3. Sport
    sports = sorted(df["Sport"].dropna().unique())

    selected_sports = st.sidebar.multiselect(
        "Sport",
        options=sports,
        default=sports
    )

    filtered_df = filtered_df[
        filtered_df["Sport"].isin(selected_sports)
    ]

    # Keep a copy before applying the gender filter
    gender_analysis_df = filtered_df.copy()

    # 4. Gender
    genders = sorted(df["Sex"].dropna().unique())
    selected_genders = st.sidebar.multiselect(
        "Gender",
        options=genders,
        default=genders,
        format_func=lambda x: {"M": "Male", "F": "Female"}.get(x, x)
    )

    filtered_df = filtered_df[
        filtered_df["Sex"].isin(selected_genders)
    ]

    return filtered_df, gender_analysis_df