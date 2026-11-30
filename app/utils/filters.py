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


def apply_medal_filters(df: pd.DataFrame) -> pd.DataFrame:
    """
    Apply filters specifically to medal records.
    """

    filtered_df = df.copy()

    st.sidebar.subheader("Medal Analysis Filters")

    # 1. Year range
    min_year = int(df["Year"].min())
    max_year = int(df["Year"].max())

    selected_years = st.sidebar.slider(
        "Medal Year Range",
        min_value=min_year,
        max_value=max_year,
        value=(min_year, max_year),
        key="medal_year_range"
    )

    filtered_df = filtered_df[
        filtered_df["Year"].between(*selected_years)
    ]

    # 2. Season
    seasons = sorted(df["Season"].dropna().unique())

    selected_seasons = st.sidebar.multiselect(
        "Medal Season",
        options=seasons,
        default=seasons,
        key="medal_seasons"
    )

    filtered_df = filtered_df[
        filtered_df["Season"].isin(selected_seasons)
    ]

    # 3. Sport
    sports = sorted(df["Sport"].dropna().unique())

    selected_sports = st.sidebar.multiselect(
        "Medal Sport",
        options=sports,
        default=sports,
        key="medal_sports"
    )

    filtered_df = filtered_df[
        filtered_df["Sport"].isin(selected_sports)
    ]

    # 4. Country
    countries = sorted(df["NOC"].dropna().unique())

    selected_countries = st.sidebar.multiselect(
        "Country (NOC)",
        options=countries,
        default=countries,
        key="medal_countries"
    )

    filtered_df = filtered_df[
        filtered_df["NOC"].isin(selected_countries)
    ]

    # 5. Medal type
    medal_types = ["Gold", "Silver", "Bronze"]

    selected_medals = st.sidebar.multiselect(
        "Medal Type",
        options=medal_types,
        default=medal_types,
        key="medal_types"
    )

    filtered_df = filtered_df[
        filtered_df["Medal"].isin(selected_medals)
    ]

    return filtered_df
