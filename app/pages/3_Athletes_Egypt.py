import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import load_data
from utils.filters import apply_filters
from utils.theme import CHART_COLORS, MEDAL_COLORS, apply_theme

st.set_page_config(
    page_title="Athletes & Egypt",
    page_icon="🏅",
    layout="wide",
)

apply_theme()

# ------------------------------------------------------------------------------
# Constants & Mappings (using exact dataset columns: Sex, region, notes, Medal)
# ------------------------------------------------------------------------------
SEX_LABELS = {"M": "Male", "F": "Female"}
SEX_COLORS = {
    "Male": CHART_COLORS[0],    # #142D4E (Navy)
    "Female": CHART_COLORS[1],  # #167D8D (Teal)
}
COMBAT_SPORTS = {"Boxing", "Wrestling", "Judo", "Taekwondo", "Fencing"}
ARAB_REGIONS = [
    "Algeria",
    "Bahrain",
    "Comoros",
    "Djibouti",
    "Egypt",
    "Iraq",
    "Jordan",
    "Kuwait",
    "Lebanon",
    "Libya",
    "Mauritania",
    "Morocco",
    "Oman",
    "Palestine",
    "Qatar",
    "Saudi Arabia",
    "Somalia",
    "Sudan",
    "Syria",
    "Tunisia",
    "United Arab Emirates",
    "Yemen",
]

# ------------------------------------------------------------------------------
# Header & Global Filters
# ------------------------------------------------------------------------------
st.title("🏅 Athlete Demographics & Egypt / Arab Nations")
st.markdown(
    "Explore athlete age, height, weight, and BMI across non-combat sports, "
    "compare medallists vs. non-medallists, and examine Egypt's Olympic history "
    "alongside all 22 Arab League nations."
)

df = load_data().copy()
filtered_df, _ = apply_filters(df)

if filtered_df.empty:
    st.warning("No records match the current sidebar filter selection.")
    st.stop()

# Flag medallist status at (ID, Games, Sport) before deduplicating multi-event entries
df["Is_Medallist_Appearance"] = (
    df["Medal"].notna().groupby([df["ID"], df["Games"], df["Sport"]]).transform("any")
)
filtered_df["Is_Medallist_Appearance"] = (
    filtered_df["Medal"]
    .notna()
    .groupby([filtered_df["ID"], filtered_df["Games"], filtered_df["Sport"]])
    .transform("any")
)
filtered_df["Sex_Label"] = filtered_df["Sex"].map(SEX_LABELS).fillna(filtered_df["Sex"])
filtered_df["BMI"] = np.where(
    filtered_df["Height"].notna()
    & filtered_df["Weight"].notna()
    & (filtered_df["Height"] > 0),
    filtered_df["Weight"] / ((filtered_df["Height"] / 100.0) ** 2),
    np.nan,
)

# Deduplicated appearances (ID + Games + Sport) so multi-event entries don't skew physical stats
unique_appearances = filtered_df.drop_duplicates(
    subset=["ID", "Games", "Sport"], keep="first"
).copy()

# Regional slice aligned with active Year, Season, Sport, and Sex filters (preserving all NOCs/regions)
min_yr, max_yr = int(filtered_df["Year"].min()), int(filtered_df["Year"].max())
regional_base = df[df["Year"].between(min_yr, max_yr)].copy()
if filtered_df["Season"].nunique() == 1 and df["Season"].nunique() > 1:
    regional_base = regional_base[regional_base["Season"] == filtered_df["Season"].iloc[0]]
if filtered_df["Sport"].nunique() == 1 and df["Sport"].nunique() > 1:
    regional_base = regional_base[regional_base["Sport"] == filtered_df["Sport"].iloc[0]]
if filtered_df["Sex"].nunique() == 1 and df["Sex"].nunique() > 1:
    regional_base = regional_base[regional_base["Sex"] == filtered_df["Sex"].iloc[0]]

egypt_slice = regional_base[regional_base["NOC"] == "EGY"]
egypt_medal_count = int(egypt_slice["Medal"].notna().sum())

st.divider()

# Top KPI Cards
k1, k2, k3, k4 = st.columns(4)
valid_ages = unique_appearances["Age"].dropna()
k1.metric("Unique Athlete-Sport Appearances", f"{len(unique_appearances):,}")
k2.metric(
    "Median Age (Appearances)",
    f"{valid_ages.median():.1f} yrs" if not valid_ages.empty else "N/A",
)
k3.metric("Egypt Unique Athletes (EGY)", f"{egypt_slice['ID'].nunique():,}")
k4.metric("Egypt Medals Won (EGY, excl. UAR)", f"{egypt_medal_count:,}")

st.divider()

# ==============================================================================
# TAB 1: NON-COMBAT ANTHROPOMETRICS & MEDALLISTS
# ==============================================================================
tab_anthro, tab_podium, tab_egypt, tab_arab = st.tabs([
    "📐 Non-Combat Anthropometrics",
    "🥇 Medallists vs. Non-Medallists",
    "🇪🇬 Egypt Performance",
    "🌍 Arab Countries Comparison",
])

with tab_anthro:
    st.header("Age, Height, Weight & BMI in Non-Combat Sports")
    st.caption(
        "Excludes combat sports (Boxing, Wrestling, Judo, Taekwondo, Fencing) and "
        "deduplicates by (ID, Games, Sport). BMI is computed only where Height and "
        "Weight are both present."
    )

    non_combat = unique_appearances[~unique_appearances["Sport"].isin(COMBAT_SPORTS)].copy()
    complete_phys = non_combat.dropna(subset=["Age", "Height", "Weight", "BMI"]).copy()

    if complete_phys.empty:
        st.info("No complete Age, Height, and Weight records available for non-combat sports under current filters.")
    else:
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            metric_choice = st.radio(
                "Physical Metric",
                options=["Height", "Weight", "BMI", "Age"],
                format_func=lambda m: {
                    "Height": "Height (cm)",
                    "Weight": "Weight (kg)",
                    "BMI": "BMI (kg/m²)",
                    "Age": "Age (years)",
                }[m],
                horizontal=True,
                key="non_combat_metric",
            )
        with c2:
            min_n = st.slider("Min Sample Size per Sport", 50, 1500, 500, step=50)
        with c3:
            top_k = st.slider("Sports Shown", 5, 25, 12)

        sport_counts = complete_phys["Sport"].value_counts()
        eligible = sport_counts[sport_counts >= min_n].index.tolist()
        if not eligible:
            eligible = sport_counts.index.tolist()
            st.caption(f"Showing all available sports (fewer than {min_n} complete records in current slice).")

        ordered_sports = (
            complete_phys[complete_phys["Sport"].isin(eligible)]
            .groupby("Sport")[metric_choice]
            .median()
            .sort_values(ascending=False)
            .head(top_k)
            .index.tolist()
        )

        plot_nc = complete_phys[complete_phys["Sport"].isin(ordered_sports)]

        fig_nc = px.box(
            plot_nc,
            x="Sport",
            y=metric_choice,
            color="Sex_Label",
            category_orders={"Sport": ordered_sports, "Sex_Label": ["Male", "Female"]},
            color_discrete_map=SEX_COLORS,
            template="plotly_white",
            labels={
                "Sport": "Sport",
                "Height": "Height (cm)",
                "Weight": "Weight (kg)",
                "BMI": "BMI (kg/m²)",
                "Age": "Age (years)",
                "Sex_Label": "Sex",
            },
            title=f"{metric_choice} Across Top Non-Combat Sports by Sex",
        )
        fig_nc.update_layout(xaxis_tickangle=-40, height=520)
        st.plotly_chart(fig_nc, use_container_width=True)

        summary_tbl = (
            plot_nc.groupby(["Sport", "Sex_Label"])[["Age", "Height", "Weight", "BMI"]]
            .agg(
                Records=("Age", "count"),
                Median_Age=("Age", "median"),
                Median_Height=("Height", "median"),
                Median_Weight=("Weight", "median"),
                Median_BMI=("BMI", "median"),
            )
            .round(1)
            .reset_index()
        )
        st.subheader("Summary Table by Sport & Sex")
        st.dataframe(summary_tbl, use_container_width=True, hide_index=True)

    st.markdown("### Key Findings & Notes")
    st.markdown(
        """
        - **Sex & sport differences:** Male athletes generally have higher median height, weight, and age than female athletes, while sport biomechanics drive wide spreads (e.g., tall stature in Basketball/Rowing vs. compact builds in Gymnastics).
        - **Missingness & BMI caveat:** Rows missing `Height` or `Weight` are excluded only from physical/BMI calculations, not from demographic or participation counts; high BMI in strength sports reflects muscle mass rather than adiposity.
        """
    )

# ==============================================================================
# TAB 2: MEDALLISTS VS NON-MEDALLISTS (NON-COMBAT SPORTS)
# ==============================================================================
with tab_podium:
    st.header("Are Medallists Older or Younger Than Non-Medallists?")
    st.caption(
        "Compares Age (and physical measurements) between medallists and non-medallists "
        "within major non-combat sports, stratified by Sex."
    )

    non_combat_age = unique_appearances[
        ~unique_appearances["Sport"].isin(COMBAT_SPORTS)
    ].dropna(subset=["Age"]).copy()
    non_combat_age["Outcome"] = np.where(
        non_combat_age["Is_Medallist_Appearance"], "Medallist", "Non-Medallist"
    )

    if non_combat_age.empty:
        st.info("No age records available for non-combat sports under current filters.")
    else:
        p_col1, p_col2 = st.columns([2, 1])
        with p_col1:
            agg_stat = st.radio(
                "Age Summary Statistic",
                ["Mean Age", "Median Age"],
                horizontal=True,
                key="age_stat_radio",
            )
        with p_col2:
            min_sport_n = st.slider("Min Appearances per Sport", 100, 2000, 1000, step=100)

        s_counts = non_combat_age["Sport"].value_counts()
        major_sports = sorted(s_counts[s_counts >= min_sport_n].index.tolist())
        if not major_sports:
            major_sports = sorted(s_counts.index.tolist())

        selected_podium_sports = st.multiselect(
            "Select Non-Combat Sports to Compare",
            options=major_sports,
            default=major_sports[:8],
        )

        if not selected_podium_sports:
            st.info("Select at least one sport to view the comparison.")
        else:
            sub_p = non_combat_age[non_combat_age["Sport"].isin(selected_podium_sports)]
            stat_fn = "mean" if agg_stat == "Mean Age" else "median"

            comp_df = (
                sub_p.groupby(["Sport", "Sex_Label", "Outcome"])["Age"]
                .agg(Count="count", Age_Val=stat_fn)
                .reset_index()
            )
            piv = comp_df.pivot(
                index=["Sport", "Sex_Label"], columns="Outcome", values="Age_Val"
            ).reset_index()
            piv["Diff_Years (Medallist - Non)"] = (
                piv.get("Medallist", np.nan) - piv.get("Non-Medallist", np.nan)
            ).round(2)

            fig_diff = px.bar(
                piv.dropna(subset=["Diff_Years (Medallist - Non)"]).sort_values(
                    "Diff_Years (Medallist - Non)"
                ),
                x="Diff_Years (Medallist - Non)",
                y="Sport",
                color="Sex_Label",
                barmode="group",
                orientation="h",
                color_discrete_map=SEX_COLORS,
                template="plotly_white",
                title=f"Age Difference ({agg_stat}: Medallist minus Non-Medallist, in Years)",
                labels={
                    "Diff_Years (Medallist - Non)": "Difference in Years (Medallist − Non-Medallist)",
                    "Sport": "Sport",
                    "Sex_Label": "Sex",
                },
            )
            fig_diff.add_vline(x=0, line_dash="dash", line_color="gray")
            fig_diff.update_layout(height=max(420, len(selected_podium_sports) * 42))
            st.plotly_chart(fig_diff, use_container_width=True)

            st.subheader("Medallist vs. Non-Medallist Age Table")
            st.dataframe(piv.round(2), use_container_width=True, hide_index=True)

    st.markdown("### Key Findings & Notes")
    st.markdown(
        """
        - **No single universal age rule:** Whether medallists are older or younger than non-medallists depends heavily on the sport and sex—precision and skill sports often show slightly younger medallists than older recreational/field entries, whereas endurance or technical disciplines vary.
        - **Selection & survivorship bias:** Athletes who reach multiple Olympic cycles or compete in higher-volume events have more opportunities to win a medal.
        """
    )

# ==============================================================================
# TAB 3: EGYPT PERFORMANCE (EGY; UAR ATTRIBUTED TO SYRIA)
# ==============================================================================
with tab_egypt:
    st.header("Egypt's Olympic Participations, Medals & Conversion Rate")
    st.caption(
        "Per project convention, United Arab Republic (NOC == 'UAR', 1960 Rome) "
        "is attributed to Syria (region == 'Syria'), so Egypt's figures use NOC == 'EGY'."
    )

    egy_df = regional_base[regional_base["NOC"] == "EGY"].copy()

    if egy_df.empty:
        st.info("No Egypt (EGY) records match the active Year / Season / Sport / Sex filters.")
    else:
        editions_count = int(egy_df["Games"].nunique())
        athlete_games = egy_df.drop_duplicates(subset=["ID", "Games"])
        athlete_app_count = int(len(athlete_games))
        app_with_medal = int(
            egy_df.groupby(["ID", "Games"])["Medal"].apply(lambda s: s.notna().any()).sum()
        )
        app_conv_rate = (app_with_medal / athlete_app_count * 100) if athlete_app_count else 0.0

        event_entries_count = int(len(egy_df))
        egy_medals = egy_df[egy_df["Medal"].notna()].copy()
        total_egy_medals = int(len(egy_medals))
        event_conv_rate = (
            (total_egy_medals / event_entries_count * 100) if event_entries_count else 0.0
        )

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Olympic Editions Attended", f"{editions_count:,}")
        m2.metric("Athlete-Games Participations", f"{athlete_app_count:,}")
        m3.metric("Total Medals Won", f"{total_egy_medals:,}")
        m4.metric("Event Entry Medal Rate", f"{event_conv_rate:.2f}%")

        st.caption(
            f"Athlete-Games appearance medal rate: **{app_conv_rate:.2f}%** "
            f"({app_with_medal:,} medal-winning athlete appearances out of {athlete_app_count:,})."
        )

        e_col1, e_col2 = st.columns(2)

        with e_col1:
            egy_by_year = (
                egy_df.groupby(["Year", "Sex"], as_index=False)
                .agg(Athlete_Entries=("ID", "count"))
            )
            fig_egy_part = px.bar(
                egy_by_year,
                x="Year",
                y="Athlete_Entries",
                color="Sex",
                barmode="stack",
                color_discrete_map=SEX_COLORS,
                template="plotly_white",
                title="Egypt Event Participations by Olympic Year & Sex",
                labels={"Year": "Olympic Year", "Athlete_Entries": "Event Entries", "Sex": "Sex"},
            )
            fig_egy_part.update_xaxes(type="category")
            fig_egy_part.update_layout(height=400)
            st.plotly_chart(fig_egy_part, use_container_width=True)

        with e_col2:
            if egy_medals.empty:
                st.info("No Egyptian medals recorded in the selected filter slice.")
            else:
                egy_sport_m = (
                    egy_medals.groupby(["Sport", "Medal"], as_index=False)
                    .size()
                    .rename(columns={"size": "Medals"})
                )
                sport_ord = (
                    egy_sport_m.groupby("Sport")["Medals"]
                    .sum()
                    .sort_values(ascending=True)
                    .index.tolist()
                )
                fig_egy_sp = px.bar(
                    egy_sport_m,
                    x="Medals",
                    y="Sport",
                    color="Medal",
                    orientation="h",
                    barmode="stack",
                    category_orders={"Sport": sport_ord, "Medal": ["Gold", "Silver", "Bronze"]},
                    color_discrete_map=MEDAL_COLORS,
                    template="plotly_white",
                    title="Egypt Medals by Sport & Medal Type",
                    labels={"Medals": "Medals Won", "Sport": "Sport"},
                )
                fig_egy_sp.update_layout(height=400)
                st.plotly_chart(fig_egy_sp, use_container_width=True)

        with st.expander("View Egypt Medal Records Table"):
            if egy_medals.empty:
                st.info("No medal rows in current slice.")
            else:
                st.dataframe(
                    egy_medals[["Year", "City", "Sport", "Event", "Name", "Sex", "Age", "Medal"]].sort_values(
                        ["Year", "Sport"]
                    ),
                    use_container_width=True,
                    hide_index=True,
                )

    st.markdown("### Key Findings & Notes")
    st.markdown(
        """
        - **Core medal sports:** Weightlifting and Wrestling account for the largest share of Egypt's medals, supplemented by podiums in Boxing, Judo, Taekwondo, Diving, and Fencing.
        - **UAR note:** Excluding `UAR` (1960) keeps Egypt's 27 medals distinct from Syria's UAR attribution.
        """
    )

# ==============================================================================
# TAB 4: ALL ARAB COUNTRIES COMPARISON
# ==============================================================================
with tab_arab:
    st.header("Arab Countries Medal Totals, Sports & Timeline")
    st.caption(
        "Covers all 22 Arab League countries via the 'region' column (mapping historical "
        "NOCs such as YAR/YMD to Yemen, LIB to Lebanon, and UAR to Syria). Team podiums "
        "are deduplicated by (region, Games, Event, Medal) so each team medal counts once."
    )

    arab_df = regional_base[regional_base["region"].isin(ARAB_REGIONS)].copy()

    if arab_df.empty:
        st.info("No Arab League records match the active Year / Season / Sport / Sex filters.")
    else:
        arab_medals_raw = arab_df[arab_df["Medal"].notna()].copy()
        arab_medals = arab_medals_raw.drop_duplicates(
            subset=["region", "Games", "Event", "Medal"]
        ).copy()

        a1, a2, a3 = st.columns(3)
        a1.metric("Total Arab Event Medals", f"{len(arab_medals):,}")
        a2.metric("Medal-Winning Arab Countries", f"{arab_medals['region'].nunique():,}")
        a3.metric("Arab Sports with Medals", f"{arab_medals['Sport'].nunique():,}")

        country_counts = (
            arab_medals.groupby(["region", "Medal"], as_index=False)
            .size()
            .rename(columns={"size": "Medals"})
        )

        if country_counts.empty:
            st.info("No Arab medals in the current filter slice.")
        else:
            totals_order = (
                country_counts.groupby("region")["Medals"]
                .sum()
                .sort_values(ascending=True)
                .index.tolist()
            )
            fig_ar_c = px.bar(
                country_counts,
                x="Medals",
                y="region",
                color="Medal",
                orientation="h",
                barmode="stack",
                category_orders={"region": totals_order, "Medal": ["Gold", "Silver", "Bronze"]},
                color_discrete_map=MEDAL_COLORS,
                template="plotly_white",
                title="Total Medals by Arab Country (Event-Level)",
                labels={"Medals": "Medals", "region": "Country (region)"},
            )
            fig_ar_c.update_layout(height=460)
            st.plotly_chart(fig_ar_c, use_container_width=True)

            ar_c1, ar_c2 = st.columns(2)

            with ar_c1:
                sport_ar = (
                    arab_medals.groupby(["Sport", "Medal"], as_index=False)
                    .size()
                    .rename(columns={"size": "Medals"})
                )
                sp_ar_order = (
                    sport_ar.groupby("Sport")["Medals"]
                    .sum()
                    .sort_values(ascending=True)
                    .index.tolist()
                )
                fig_ar_s = px.bar(
                    sport_ar,
                    x="Medals",
                    y="Sport",
                    color="Medal",
                    orientation="h",
                    barmode="stack",
                    category_orders={"Sport": sp_ar_order, "Medal": ["Gold", "Silver", "Bronze"]},
                    color_discrete_map=MEDAL_COLORS,
                    template="plotly_white",
                    title="Arab Medals by Sport",
                    labels={"Medals": "Medals", "Sport": "Sport"},
                )
                fig_ar_s.update_layout(height=420)
                st.plotly_chart(fig_ar_s, use_container_width=True)

            with ar_c2:
                timeline_ar = (
                    arab_medals.groupby(["Year", "region"], as_index=False)
                    .size()
                    .rename(columns={"size": "Medals"})
                )
                fig_ar_t = px.bar(
                    timeline_ar,
                    x="Year",
                    y="Medals",
                    color="region",
                    barmode="stack",
                    template="plotly_white",
                    title="Timeline of Arab Olympic Medals by Year & Country",
                    labels={"Year": "Olympic Year", "Medals": "Medals", "region": "Country"},
                )
                fig_ar_t.update_xaxes(type="category")
                fig_ar_t.update_layout(height=420)
                st.plotly_chart(fig_ar_t, use_container_width=True)

            piv_ar = (
                country_counts.pivot(index="region", columns="Medal", values="Medals")
                .fillna(0)
                .astype(int)
            )
            for col_m in ["Gold", "Silver", "Bronze"]:
                if col_m not in piv_ar.columns:
                    piv_ar[col_m] = 0
            piv_ar = piv_ar[["Gold", "Silver", "Bronze"]]
            piv_ar["Total"] = piv_ar.sum(axis=1)
            piv_ar = piv_ar.sort_values(["Total", "Gold", "Silver"], ascending=False).reset_index()
            st.subheader("Arab Nations Medal Leaderboard")
            st.dataframe(piv_ar, use_container_width=True, hide_index=True)

    st.markdown("### Key Findings & Notes")
    st.markdown(
        """
        - **Regional leaders & sport profiles:** Egypt leads Arab medal totals, followed by Morocco, Algeria, and Tunisia; across the region, Athletics and Boxing account for the largest medal shares alongside Weightlifting and Wrestling.
        - **Historical coverage:** Several Arab nations entered the Olympics later than 1912–1928, shaping cumulative totals across the timeline.
        """
    )
