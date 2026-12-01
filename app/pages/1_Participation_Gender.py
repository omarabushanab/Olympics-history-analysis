import streamlit as st
import pandas as pd
import plotly.express as px

from utils.data_loader import load_data
from utils.filters import apply_filters

st.set_page_config(
    page_title= "Participation & Gender",
    page_icon= "🏅",
    layout= "wide"
)
from utils.theme import apply_theme

apply_theme()

st.title("🏅 Olympic Participation & Gender")

st.markdown("""
Explore the evolution of Olympic participation, the growth of
female representation, and gender distribution across sports.
""")

st.divider()

df = load_data()

filtered_df, gender_analysis_df = apply_filters(df)

st.subheader("Olympic Participation Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="Unique Athletes",
        value=f"{filtered_df['ID'].nunique():,}"
    )

with col2:
    st.metric(
        label="Athlete-Event Entries",
        value=f"{len(filtered_df):,}"
    )

with col3:
    st.metric(
        label="Participating NOCs",
        value=f"{filtered_df['NOC'].nunique():,}"
    )


yearly_participation = filtered_df.groupby(
    ['Year', 'Season']
).agg(
    unique_athletes=('ID', 'nunique')
).reset_index()

fig_athletes = px.line(
    yearly_participation,
    x="Year",
    y="unique_athletes",
    color="Season",
    markers=True,
    title="Number of Unique Athletes Over Time",
    labels={
        "Year": "Olympic Year",
        "unique_athletes": "Number of Unique Athletes",
        "Season": "Olympic Season"
    }
)

st.plotly_chart(fig_athletes, use_container_width=True)

sports_evolution = filtered_df.groupby(
    ['Year', 'Season']
).agg(
    total_sports=('Sport', 'nunique'),
    total_events=('Event', 'nunique')
).reset_index()

fig_sports = px.line(
    sports_evolution,
    x="Year",
    y="total_sports",
    color="Season",
    markers=True,
    title="Evolution of Olympic Sports",
    labels={
        "Year": "Olympic Year",
        "total_sports": "Number of Sports",
        "Season": "Season"
    }
)


fig_events = px.line(
    sports_evolution,
    x="Year",
    y="total_events",
    color="Season",
    markers=True,
    title="Evolution of Olympic Events",
    labels={
        "Year": "Olympic Year",
        "total_events": "Number of Events",
        "Season": "Season"
    }
)

col1, col2 = st.columns(2)

with col1:
    st.plotly_chart(fig_sports, use_container_width=True)

with col2:
    st.plotly_chart(fig_events, use_container_width=True)

st.divider()
st.subheader("Gender Analysis")

gender_participation = gender_analysis_df.groupby(
    ['Year', 'Season', 'Sex']
).agg(
    unique_athletes=('ID', 'nunique')
).reset_index()
gender_pivot = gender_participation.pivot_table(
    index=['Year', 'Season'],
    columns='Sex',
    values='unique_athletes',
    fill_value=0
).reset_index()

gender_pivot = gender_pivot.reindex(
    columns=['Year', 'Season', 'F', 'M'],
    fill_value=0
)
gender_pivot['female_percentage'] = (
    gender_pivot['F'] /
    (gender_pivot['F'] + gender_pivot['M'])
) * 100
fig_gender = px.line(
    gender_pivot,
    x="Year",
    y="female_percentage",
    color="Season",
    markers=True,
    title="Female Participation Over Time",
    labels={
        "Year": "Olympic Year",
        "female_percentage": "Female Athletes (%)",
        "Season": "Olympic Season"
    }
)

fig_gender.update_layout(
    yaxis=dict(range=[0, 100])
)

if gender_pivot.empty:
    st.info("No data available for the selected filters.")
else:
    st.plotly_chart(fig_gender, use_container_width=True)
sport_gender = gender_analysis_df.groupby(
    ['Sport', 'Sex']
).agg(
    unique_athletes=('ID', 'nunique')
).reset_index()

sport_gender_pivot = sport_gender.pivot_table(
    index='Sport',
    columns='Sex',
    values='unique_athletes',
    fill_value=0
).reset_index()
sport_gender_pivot = sport_gender_pivot.reindex(
    columns=['Sport', 'F', 'M'],
    fill_value=0
)

sport_gender_pivot['female_percentage'] = (
    sport_gender_pivot['F'] /
    (sport_gender_pivot['F'] + sport_gender_pivot['M'])
) * 100


fig_sport_gender = px.bar(
    sport_gender_pivot.sort_values(
        'female_percentage',
        ascending=True
    ),
    x='female_percentage',
    y='Sport',
    orientation='h',
    title='Female Representation Across Olympic Sports',
    labels={
        'female_percentage': 'Female Athletes (%)',
        'Sport': 'Sport'
    },
    text_auto='.1f'
)

fig_sport_gender.update_layout(
    xaxis=dict(
        range=[0, 100],
        tickmode='linear',
        tick0=0,
        dtick=10
    ),
    height=1000
)

if sport_gender_pivot.empty:
    st.info("No data available for the selected filters.")
else:
    st.plotly_chart(
        fig_sport_gender,
        use_container_width=True
    )