import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.data_loader import (
    load_medal_awards,
    load_country_medals,
    load_country_medals_since_2000,
    load_hosting_comparison,
    load_gender_medals,
    load_gender_yearly
)
from utils.theme import apply_theme, CHART_COLORS, MEDAL_COLORS

st.set_page_config(
    page_title="Olympic Medal Analysis",
    page_icon="🏅",
    layout="wide"
)
apply_theme()
st.title("🏅 Olympic Medal Analysis")


@st.cache_data
def load_csv(name, usecols=None):
    """Small cached loader for files that are not in utils.data_loader."""
    return pd.read_csv(f"data/processed/{name}", usecols=usecols)


medal_awards = load_medal_awards()

country_tab, hosting_tab, gender_tab, methodology_tab = st.tabs([
    "Country Performance",
    "Hosting Advantage",
    "Gender Analysis",
    "Medal Methodology"
])

# =====================================================================
# TAB 1: COUNTRY PERFORMANCE
# =====================================================================
with country_tab:
    st.header("🌍 Olympic Country Performance")
    st.caption("Explore Olympic medal achievements across countries.")

    col_a, col_b = st.columns([2, 1])
    with col_a:
        period = st.radio(
            "Select Period",
            ["All Time", "Since 2000"],
            horizontal=True
        )
    with col_b:
        top_n = st.slider("Number of countries", 5, 20, 10)

    if period == "All Time":
        country_df = load_country_medals().copy()
    else:
        country_df = load_country_medals_since_2000().copy()

    top_countries = (
        country_df
        .sort_values("total_medals", ascending=False)
        .head(top_n)
        .copy()
    )
    country_order = top_countries["NOC"].tolist()

    # KPIs
    col1, col2, col3 = st.columns(3)
    top_country = top_countries.iloc[0]

    col1.metric("Total Medal Awards", f"{int(country_df['total_medals'].sum()):,}")
    col2.metric("Medal-Winning Countries", country_df["NOC"].nunique())
    col3.metric(
        "Top Country",
        top_country["NOC"],
        f"{int(top_country['total_medals']):,} medals",
        delta_color="off"
    )

    st.divider()

    # Chart 1: top countries
    st.subheader(f"Top {top_n} Countries by Medal Count")

    fig = px.bar(
        top_countries.sort_values("total_medals"),
        x="total_medals",
        y="NOC",
        orientation="h",
        color="NOC",
        color_discrete_sequence=CHART_COLORS,
        labels={"total_medals": "Total Medals", "NOC": "Country Code"}
    )
    fig.update_layout(
        showlegend=False,
        xaxis_title="Total Medal Awards",
        yaxis_title="",
        template="plotly_white"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Chart 2: stacked medal breakdown
    st.subheader("Medal Breakdown by Country")

    fig = px.bar(
        top_countries,
        x="NOC",
        y=["gold", "silver", "bronze"],
        barmode="stack",
        category_orders={"NOC": country_order},
        color_discrete_map={
            "gold": MEDAL_COLORS["Gold"],
            "silver": MEDAL_COLORS["Silver"],
            "bronze": MEDAL_COLORS["Bronze"]
        },
        labels={"value": "Medal Awards", "NOC": "Country Code", "variable": "Medal Type"}
    )
    fig.update_layout(
        template="plotly_white",
        xaxis_title="Country",
        yaxis_title="Medal Awards",
        legend_title="Medal Type"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Chart 3 (new): gold share
    st.subheader("Gold Medal Share by Country")
    st.caption("Percentage of each country's medals that are gold.")

    top_countries["gold_share"] = (
        top_countries["gold"] / top_countries["total_medals"] * 100
    )

    fig = px.bar(
        top_countries.sort_values("gold_share", ascending=False),
        x="NOC",
        y="gold_share",
        color_discrete_sequence=[MEDAL_COLORS["Gold"]],
        labels={"gold_share": "Gold Share (%)", "NOC": "Country Code"},
        text=top_countries.sort_values("gold_share", ascending=False)["gold_share"].round(1)
    )
    fig.update_traces(texttemplate="%{text}%", textposition="outside")
    fig.update_layout(template="plotly_white", yaxis_ticksuffix="%", xaxis_title="Country")
    st.plotly_chart(fig, use_container_width=True)

    # Chart 4 (new): medals over time
    st.subheader("Medal Awards Over Time")

    t1, t2 = st.columns([3, 1])
    with t2:
        season_choice = st.radio(
            "Season", ["All", "Summer", "Winter"], key="trend_season"
        )
    with t1:
        selected = st.multiselect(
            "Compare countries",
            options=sorted(country_df["NOC"].unique()),
            default=country_order[:5]
        )

    trend_df = medal_awards.copy()
    if period == "Since 2000":
        trend_df = trend_df[trend_df["Year"] >= 2000]
    if season_choice != "All":
        trend_df = trend_df[trend_df["Season"] == season_choice]

    if selected:
        trend = (
            trend_df[trend_df["NOC"].isin(selected)]
            .groupby(["Year", "NOC"])
            .size()
            .reset_index(name="Medal_Awards")
        )
        fig = px.line(
            trend,
            x="Year",
            y="Medal_Awards",
            color="NOC",
            markers=True,
            color_discrete_sequence=CHART_COLORS,
            labels={"Medal_Awards": "Medal Awards", "NOC": "Country"}
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Select at least one country to see its trend.")

    # Table
    st.subheader("Country Medal Statistics")
    st.dataframe(
        top_countries.drop(columns="gold_share"),
        use_container_width=True,
        hide_index=True
    )

    st.divider()
    st.subheader("🔍 Observations & Key Findings")

    second_country = top_countries.iloc[1]

    st.markdown(f"""
    - **Leading country:** {top_country['NOC']} ranks first with
      {int(top_country['total_medals']):,} medal awards.
    - **Second place:** {second_country['NOC']} follows with
      {int(second_country['total_medals']):,} medal awards.
    - **Medal distribution:** The stacked chart shows how gold, silver,
      and bronze awards contribute to each country's total.
    - **Historical performance:** The selected period affects the ranking,
      so countries' relative positions may differ between All Time and Since 2000.
    """)

    st.subheader("💡 Conclusion")
    st.info(
        f"{top_country['NOC']} leads the selected period in adjusted medal "
        "awards. However, total medal counts alone do not explain the reasons "
        "behind a country's success. Comparing gold, silver, and bronze "
        "distributions provides a more complete picture of performance."
    )

# =====================================================================
# TAB 2: HOSTING ADVANTAGE
# =====================================================================
with hosting_tab:
    st.header("🏟️ Does Hosting the Olympics Improve Medal Performance?")
    st.caption(
        "Compare each host country's medal records with its performance "
        "in the previous Olympic edition (athlete-level medal records)."
    )

    hosting_df = load_hosting_comparison().copy()

    seasons = ["All"] + sorted(hosting_df["Season"].dropna().unique().tolist())
    selected_season = st.selectbox("Select Olympic Season", seasons)

    if selected_season != "All":
        hosting_df = hosting_df[hosting_df["Season"] == selected_season]

    hosting_df = hosting_df.dropna(
        subset=["Medals_Previous", "Medals_Hosting", "Medal_Change"]
    ).copy()

    if hosting_df.empty:
        st.warning("No hosting comparison data available for this selection.")
    else:
        # Unique label per edition (a country can host several times)
        hosting_df["Edition"] = (
            hosting_df["Year"].astype(int).astype(str) + " "
            + hosting_df["Season"] + " - " + hosting_df["Host_Country"]
        )
        hosting_df = hosting_df.sort_values(["Year", "Season"]).reset_index(drop=True)
        hosting_df["Performance"] = hosting_df["Medal_Change"].apply(
            lambda x: "Increased" if x > 0 else "Decreased" if x < 0 else "No Change"
        )

        total_editions = len(hosting_df)
        increased = int((hosting_df["Medal_Change"] > 0).sum())
        decreased = int((hosting_df["Medal_Change"] < 0).sum())
        unchanged = int((hosting_df["Medal_Change"] == 0).sum())
        increase_percentage = increased / total_editions * 100

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Host Editions", total_editions)
        col2.metric("Increased Medals", increased)
        col3.metric("Decreased Medals", decreased)
        col4.metric("Increase Rate", f"{increase_percentage:.1f}%")

        st.divider()

        # Chart 1: previous vs hosting
        st.subheader("Medal Records: Previous Edition vs Hosting Edition")

        comparison_long = hosting_df.melt(
            id_vars=["Edition", "Year", "City", "Host_Country"],
            value_vars=["Medals_Previous", "Medals_Hosting"],
            var_name="Edition_Type",
            value_name="Medal_Records"
        )
        comparison_long["Edition_Type"] = comparison_long["Edition_Type"].map({
            "Medals_Previous": "Previous Edition",
            "Medals_Hosting": "Hosting Edition"
        })

        fig = px.bar(
            comparison_long,
            x="Edition",
            y="Medal_Records",
            color="Edition_Type",
            barmode="group",
            category_orders={"Edition": hosting_df["Edition"].tolist()},
            hover_data=["City", "Host_Country"],
            color_discrete_map={
                "Previous Edition": "#7C91A8",
                "Hosting Edition": "#167D8D"
            },
            labels={
                "Edition": "Olympic Edition",
                "Medal_Records": "Medal Records",
                "Edition_Type": "Edition"
            }
        )
        fig.update_layout(template="plotly_white", xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

        # Chart 2: change
        st.subheader("Change in Medal Records When Hosting")

        fig = px.bar(
            hosting_df.sort_values("Medal_Change"),
            x="Medal_Change",
            y="Edition",
            orientation="h",
            color="Performance",
            hover_data=["City", "Medals_Previous", "Medals_Hosting"],
            color_discrete_map={
                "Increased": "#167D8D",
                "Decreased": "#C45B5B",
                "No Change": "#AAB7C4"
            },
            labels={"Medal_Change": "Change in Medal Records", "Edition": ""}
        )
        fig.update_layout(
            template="plotly_white",
            height=max(400, 22 * total_editions)
        )
        st.plotly_chart(fig, use_container_width=True)

        # Chart 3 (new): scatter previous vs hosting
        st.subheader("Previous vs Hosting Performance")
        st.caption("Points above the dashed line won more medals when hosting.")

        max_val = float(max(
            hosting_df["Medals_Previous"].max(),
            hosting_df["Medals_Hosting"].max()
        ))

        fig = px.scatter(
            hosting_df,
            x="Medals_Previous",
            y="Medals_Hosting",
            color="Performance",
            hover_name="Edition",
            color_discrete_map={
                "Increased": "#167D8D",
                "Decreased": "#C45B5B",
                "No Change": "#AAB7C4"
            },
            labels={
                "Medals_Previous": "Medal Records (Previous Edition)",
                "Medals_Hosting": "Medal Records (Hosting Edition)"
            }
        )
        fig.add_shape(
            type="line", x0=0, y0=0, x1=max_val, y1=max_val,
            line=dict(dash="dash", color="gray")
        )
        fig.update_traces(marker=dict(size=10))
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

        # Chart 4 (new): performance split
        st.subheader("Share of Editions by Outcome")

        outcome = (
            hosting_df["Performance"].value_counts()
            .rename_axis("Performance").reset_index(name="Editions")
        )
        fig = px.pie(
            outcome,
            names="Performance",
            values="Editions",
            hole=0.45,
            color="Performance",
            color_discrete_map={
                "Increased": "#167D8D",
                "Decreased": "#C45B5B",
                "No Change": "#AAB7C4"
            }
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

        # Table
        st.subheader("Hosting Comparison Details")
        st.dataframe(
            hosting_df.drop(columns=["Performance"]),
            use_container_width=True,
            hide_index=True
        )

        st.divider()
        st.subheader("🔍 Observations & Key Findings")

        average_change = hosting_df["Medal_Change"].mean()

        st.markdown(f"""
        - **Editions analyzed:** {total_editions} host editions have valid
          previous-edition comparisons.
        - **Improved performance:** {increased} editions ({increase_percentage:.1f}%)
          recorded an increase in medal records.
        - **Declined performance:** {decreased} editions recorded fewer medal records.
        - **Unchanged performance:** {unchanged} editions recorded no change.
        - **Average change:** {average_change:+.2f} medal records per hosting
          edition compared with the previous edition.
        """)

        st.subheader("💡 Conclusion")

        if increased > decreased:
            conclusion = (
                "In this dataset, more host editions experienced an increase "
                "in medal records than a decrease compared with their previous "
                "Olympic appearance."
            )
        elif decreased > increased:
            conclusion = (
                "In this dataset, more host editions experienced a decrease "
                "in medal records than an increase compared with their previous "
                "Olympic appearance."
            )
        else:
            conclusion = (
                "In this dataset, increases and decreases in medal records "
                "occurred equally often among the compared host editions."
            )

        st.info(
            conclusion +
            " This suggests a possible hosting-related performance pattern, "
            "but it does not prove that hosting caused the change. Other factors, "
            "such as national investment, athlete development, and historical "
            "changes in Olympic participation, may also contribute."
        )

# =====================================================================
# TAB 3: GENDER ANALYSIS
# =====================================================================
with gender_tab:
    st.header("👩‍🦰 Gender Analysis of Olympic Medal Records")
    st.caption(
        "Explore the distribution and historical evolution of male "
        "and female athlete medal records."
    )

    gender_labels = {"M": "Male", "F": "Female"}

    # .copy() so cached data is never modified
    gender_df = load_gender_medals().copy()
    gender_df["Sex"] = gender_df["Sex"].map(gender_labels).fillna(gender_df["Sex"])

    yearly_df = load_gender_yearly().copy()
    yearly_df = yearly_df.rename(columns={"M": "Male", "F": "Female"})
    yearly_df = yearly_df[["Year", "Male", "Female"]].sort_values("Year").reset_index(drop=True)
    yearly_df["Total"] = yearly_df["Male"] + yearly_df["Female"]
    yearly_df["Female_Percentage"] = yearly_df["Female"] / yearly_df["Total"] * 100

    # gender_medals has one row per (Sex, Medal) -> aggregate per Sex
    gender_totals = gender_df.groupby("Sex", as_index=False)["Medal_Records"].sum()

    total_records = int(gender_totals["Medal_Records"].sum())
    male_records = int(gender_totals.loc[gender_totals["Sex"] == "Male", "Medal_Records"].sum())
    female_records = int(gender_totals.loc[gender_totals["Sex"] == "Female", "Medal_Records"].sum())

    female_percentage = female_records / total_records * 100 if total_records else 0
    male_percentage = male_records / total_records * 100 if total_records else 0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Medal Records", f"{total_records:,}")
    col2.metric("Male Medal Records", f"{male_records:,}")
    col3.metric("Female Medal Records", f"{female_records:,}")
    col4.metric("Female Share", f"{female_percentage:.1f}%")

    st.divider()

    gender_colors = {"Male": "#142D4E", "Female": "#D6A84B"}

    # Chart 1 + 2: overall pie and medal-type breakdown
    left, right = st.columns(2)

    with left:
        st.subheader("Overall Medal Records by Gender")
        fig = px.pie(
            gender_totals,
            names="Sex",
            values="Medal_Records",
            hole=0.45,
            color="Sex",
            color_discrete_map=gender_colors
        )
        fig.update_traces(
            textinfo="percent+label",
            hovertemplate="%{label}: %{value:,} records<extra></extra>"
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Medal Type by Gender")
        fig = px.bar(
            gender_df,
            x="Medal",
            y="Medal_Records",
            color="Sex",
            barmode="group",
            category_orders={"Medal": ["Gold", "Silver", "Bronze"]},
            color_discrete_map=gender_colors,
            labels={"Medal_Records": "Medal Records", "Medal": "Medal Type"}
        )
        fig.update_layout(template="plotly_white")
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Chart 3: trends over time
    st.subheader("Gender Medal Records Over Time")

    yearly_long = yearly_df.melt(
        id_vars="Year",
        value_vars=["Male", "Female"],
        var_name="Gender",
        value_name="Medal_Records"
    )

    fig = px.line(
        yearly_long,
        x="Year",
        y="Medal_Records",
        color="Gender",
        markers=True,
        color_discrete_map=gender_colors,
        labels={"Year": "Olympic Year", "Medal_Records": "Athlete Medal Records"}
    )
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Chart 4: female share (px.area has no `markers` argument)
    st.subheader("Female Share of Medal Records Over Time")

    fig = px.area(
        yearly_df,
        x="Year",
        y="Female_Percentage",
        color_discrete_sequence=["#D6A84B"],
        labels={"Year": "Olympic Year", "Female_Percentage": "Female Share (%)"}
    )
    fig.add_hline(
        y=50, line_dash="dash", line_color="gray",
        annotation_text="Gender parity (50%)", annotation_position="top left"
    )
    fig.update_layout(
        template="plotly_white",
        yaxis_ticksuffix="%",
        yaxis_range=[0, 100]
    )
    st.plotly_chart(fig, use_container_width=True)

    # Chart 5 (new): stacked share male vs female
    st.subheader("Male vs Female Share Comparison")

    share_long = yearly_df.assign(
        Male_Percentage=100 - yearly_df["Female_Percentage"]
    ).melt(
        id_vars="Year",
        value_vars=["Male_Percentage", "Female_Percentage"],
        var_name="Gender",
        value_name="Share"
    )
    share_long["Gender"] = share_long["Gender"].map({
        "Male_Percentage": "Male",
        "Female_Percentage": "Female"
    })

    fig = px.bar(
        share_long,
        x="Year",
        y="Share",
        color="Gender",
        barmode="stack",
        color_discrete_map=gender_colors,
        labels={"Share": "Share of Medal Records (%)", "Year": "Olympic Year"}
    )
    fig.update_layout(template="plotly_white", yaxis_ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)

    # Observations
    st.divider()
    st.subheader("🔍 Observations & Key Findings")

    st.markdown(f"""
    - **Overall distribution:** Female athletes account for
      **{female_percentage:.1f}%** of all medal records, while male
      athletes account for **{male_percentage:.1f}%**.
    - **Historical trend:** The yearly chart shows how female and male
      medal records have changed across Olympic editions.
    - **Female representation:** The female-share chart highlights
      the evolution of women's representation in medal records over time.
    """)

    valid_years = yearly_df[yearly_df["Total"] > 0]

    if not valid_years.empty:
        first_year = valid_years.iloc[0]
        last_year = valid_years.iloc[-1]

        st.markdown(
            f"- **Change over time:** Female share changed from "
            f"{first_year['Female_Percentage']:.1f}% in {int(first_year['Year'])} "
            f"to {last_year['Female_Percentage']:.1f}% in "
            f"{int(last_year['Year'])}."
        )

        st.subheader("💡 Conclusion")

        if last_year["Female_Percentage"] > first_year["Female_Percentage"]:
            conclusion = (
                "Female representation in Olympic medal records has "
                "increased over the analyzed period."
            )
        elif last_year["Female_Percentage"] < first_year["Female_Percentage"]:
            conclusion = (
                "Female representation in Olympic medal records has "
                "decreased between the first and last analyzed editions."
            )
        else:
            conclusion = (
                "Female representation in Olympic medal records remained "
                "at a similar level between the first and last analyzed editions."
            )

        st.info(
            conclusion +
            " This reflects a long-term change in women's representation "
            "in Olympic competition and medal records."
        )

# =====================================================================
# TAB 4: MEDAL METHODOLOGY
# =====================================================================
with methodology_tab:
    st.header("📊 Understanding Olympic Medal Counting")
    st.caption(
        "Why do athlete medal records differ from the number of "
        "unique medal awards?"
    )

    medal_records = load_csv(
        "medal_records.csv", usecols=["NOC", "Year", "Medal", "Event_Type"]
    )
    raw_vs_adjusted = load_csv("raw_vs_adjusted_medals.csv")
    event_breakdown = load_csv("medal_breakdown_event_type.csv")

    # Computed from data instead of hard-coded
    raw_records = len(medal_records)
    adjusted_awards = len(medal_awards)
    consolidated_records = raw_records - adjusted_awards
    reduction_percentage = (
        consolidated_records / raw_records * 100 if raw_records else 0
    )

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Raw Athlete Medal Records", f"{raw_records:,}")
    col2.metric("Adjusted Medal Awards", f"{adjusted_awards:,}")
    col3.metric("Consolidated Records", f"{consolidated_records:,}")
    col4.metric("Reduction", f"{reduction_percentage:.1f}%")

    st.divider()

    st.subheader("Why Are the Numbers Different?")
    st.markdown("""
    In the original Olympic dataset, each athlete participating in a
    team or pair event has an individual row associated with the
    same medal award.

    For example, if a football team wins a gold medal, each player
    appears in the dataset with a gold medal record. However, the
    country receives one gold medal award for that event.
    """)

    # Chart 1: waterfall
    st.subheader("From Athlete Medal Records to Adjusted Medal Awards")

    fig = go.Figure(go.Waterfall(
        name="Medal Counting",
        orientation="v",
        measure=["absolute", "relative", "total"],
        x=[
            "Raw Athlete Medal Records",
            "Consolidated Team/Pair Records",
            "Adjusted Medal Awards"
        ],
        y=[raw_records, -consolidated_records, 0],
        text=[
            f"{raw_records:,}",
            f"-{consolidated_records:,}",
            f"{adjusted_awards:,}"
        ],
        textposition="outside",
        connector={"line": {"color": "#AAB7C4"}},
        increasing={"marker": {"color": "#167D8D"}},
        decreasing={"marker": {"color": "#D6A84B"}},
        totals={"marker": {"color": "#142D4E"}}
    ))
    fig.update_layout(
        template="plotly_white",
        showlegend=False,
        yaxis_title="Number of Records / Awards",
        xaxis_title="Counting Process",
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Event type tables (computed from the two datasets)
    event_types = ["Individual", "Pair", "Team"]
    type_df = pd.DataFrame({
        "Event_Type": event_types,
        "Raw Records": [int((medal_records["Event_Type"] == t).sum()) for t in event_types],
        "Adjusted Awards": [int((medal_awards["Event_Type"] == t).sum()) for t in event_types],
    })
    type_df["Consolidated"] = type_df["Raw Records"] - type_df["Adjusted Awards"]

    st.subheader("Medal Records by Event Type")
    st.markdown("""
    We classified medal events into three categories:
    - **Individual:** Events where athletes compete individually.
    - **Pair:** Events involving two athletes or paired competitors.
    - **Team:** Events involving teams or multiple athletes.
    """)

    left, right = st.columns(2)

    with left:
        fig = px.treemap(
            type_df,
            path=["Event_Type"],
            values="Raw Records",
            color="Event_Type",
            color_discrete_sequence=CHART_COLORS,
            title="Athlete Medal Records by Event Type"
        )
        fig.update_traces(
            textinfo="label+value+percent root",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Medal Records: %{value:,}<br>"
                "Share: %{percentRoot:.1%}"
                "<extra></extra>"
            )
        )
        fig.update_layout(template="plotly_white", height=450)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        type_long = type_df.melt(
            id_vars="Event_Type",
            value_vars=["Raw Records", "Adjusted Awards"],
            var_name="Counting Method",
            value_name="Count"
        )
        fig = px.bar(
            type_long,
            x="Event_Type",
            y="Count",
            color="Counting Method",
            barmode="group",
            color_discrete_map={
                "Raw Records": "#D6A84B",
                "Adjusted Awards": "#142D4E"
            },
            title="Raw Records vs Adjusted Awards by Event Type",
            labels={"Event_Type": "Event Type"}
        )
        fig.update_layout(template="plotly_white", height=450)
        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Chart: raw vs adjusted by country
    st.subheader("Raw Records vs Adjusted Medal Awards by Country")

    top_raw = raw_vs_adjusted.sort_values(
        "Raw Athlete Records", ascending=False
    ).head(10)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=top_raw["NOC"], y=top_raw["Raw Athlete Records"],
        name="Raw Athlete Records", marker_color="#D6A84B"
    ))
    fig.add_trace(go.Bar(
        x=top_raw["NOC"], y=top_raw["Adjusted Medal Awards"],
        name="Adjusted Medal Awards", marker_color="#142D4E"
    ))
    fig.update_layout(
        template="plotly_white",
        barmode="group",
        xaxis_title="Country (NOC)",
        yaxis_title="Medal Records / Awards"
    )
    st.plotly_chart(fig, use_container_width=True)

    # Chart: inflation by country
    st.subheader("How Much Does Raw Counting Inflate Totals?")
    st.caption(
        "Raw records divided by adjusted awards, minus 1 "
        "(countries with at least 100 adjusted awards)."
    )

    inflation = raw_vs_adjusted[raw_vs_adjusted["Adjusted Medal Awards"] >= 100].copy()
    inflation["Inflation_%"] = (
        inflation["Raw Athlete Records"] / inflation["Adjusted Medal Awards"] - 1
    ) * 100
    inflation = inflation.sort_values("Inflation_%", ascending=False).head(15)

    fig = px.bar(
        inflation,
        x="NOC",
        y="Inflation_%",
        color_discrete_sequence=["#167D8D"],
        labels={"Inflation_%": "Inflation (%)", "NOC": "Country (NOC)"},
        hover_data=["Raw Athlete Records", "Adjusted Medal Awards"]
    )
    fig.update_layout(template="plotly_white", yaxis_ticksuffix="%")
    st.plotly_chart(fig, use_container_width=True)

    # Chart: adjusted awards by event type per country
    st.subheader("Adjusted Medal Awards by Event Type")

    event_breakdown = event_breakdown.copy()
    type_cols = [c for c in event_types if c in event_breakdown.columns]
    event_breakdown["Total"] = event_breakdown[type_cols].sum(axis=1)
    top_event = event_breakdown.sort_values("Total", ascending=False).head(10)

    event_long = top_event.melt(
        id_vars="NOC",
        value_vars=type_cols,
        var_name="Event Type",
        value_name="Medal Awards"
    )
    fig = px.bar(
        event_long,
        x="NOC",
        y="Medal Awards",
        color="Event Type",
        barmode="stack",
        category_orders={"NOC": top_event["NOC"].tolist()},
        color_discrete_sequence=CHART_COLORS,
        labels={"NOC": "Country (NOC)"}
    )
    fig.update_layout(template="plotly_white")
    st.plotly_chart(fig, use_container_width=True)

    # Methodology
    st.subheader("How Did We Calculate Adjusted Medal Awards?")
    st.markdown("""
    1. Started with the cleaned Olympic athlete-event dataset.
    2. Selected records with a medal (Gold, Silver, or Bronze).
    3. Classified events as Individual, Pair, or Team using event names,
       keywords, and manual corrections.
    4. Kept individual medal records as they were.
    5. Consolidated pair and team records using the combination of
       Olympic edition, sport, event, NOC, team, and medal type.
    6. Combined the individual records with the consolidated pair/team
       entries to estimate the number of medal awards.
    """)

    st.warning(
        "The adjusted medal awards are analytical estimates based on "
        "our event classification and deduplication rules. They are "
        "not an official Olympic medal table."
    )

    st.divider()
    st.subheader("🔍 Observations & Key Findings")

    st.markdown(f"""
    - **Raw dataset:** Contains {raw_records:,} athlete medal records.
    - **Adjusted dataset:** Contains {adjusted_awards:,} estimated medal awards.
    - **Consolidation:** {consolidated_records:,} records were consolidated.
    - **Reduction:** The adjusted count is approximately
      {reduction_percentage:.1f}% lower than the raw athlete-record count.
    - **Main reason:** Team and pair events can produce multiple athlete
      records for a single medal award.
    """)

    st.subheader("💡 Conclusion")
    st.info(
        "Counting athlete medal records directly can overestimate the "
        "number of unique medal awards, particularly for team and pair "
        "events. Our adjustment provides a more suitable analytical "
        "estimate for country-level medal comparisons, while its accuracy "
        "depends on the event classification and deduplication rules."
    )