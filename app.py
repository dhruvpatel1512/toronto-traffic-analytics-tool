import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.data_loader import load_data
from src.hourly import collisions_by_hour, get_peak_hour, collisions_by_hour
from src.neighbourhood import top_10_neighbourhoods, plot_top_neighbourhoods, collisions_by_neighbourhood, NEIGHBOURHOOD_COL
from src.severity_analysis import fatal_collisions, collision_severity

st.set_page_config(
    page_title="Toronto Traffic Collisions",
    layout="wide"
)
 
 
# track which page the user is on
if "page" not in st.session_state:
    st.session_state.page = "Home"
 
 
# sidebar navigation using buttons
st.sidebar.title("Navigation")
st.sidebar.write("---")
 
nav_items = {
    "Home": "Home",
    "Hourly Analysis": "Hourly",
    "Neighbourhood Analysis": "Neighbourhood",
}
 
for label, page_name in nav_items.items():
    if st.sidebar.button(label, use_container_width=True):
        st.session_state.page = page_name
 
st.sidebar.write("---")
st.title("Toronto Traffic Collision Analytics")
st.write("This dashboard analyzes collision patterns across Toronto using city open data (2014 to 2025).")


# load data directly from the data folder
data_path = os.path.join(os.path.dirname(__file__), "data", "Traffic_Collisions_Open_Data.csv")
df = load_data(data_path)
 
if df is None:
    st.error("Could not load data/Traffic_Collisions_Open_Data.csv. Make sure the file is in the data folder.")
    st.stop()
    raise SystemExit("No data loaded. Run with:  streamlit run app.py")
# current page
page = st.session_state.page
 
 
# HOME PAGE
if page == "Home":
    
 
    st.subheader("Key Stats")
 
    total_collisions = len(df)
    fatal_df = fatal_collisions(df)
    fatal_count = len(fatal_df)
    peak_hour = get_peak_hour(df)
    peak_hour_label = f"{peak_hour:02d}:00" if peak_hour >= 0 else "N/A"
 
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Collisions", f"{total_collisions:,}")
    with col2:
        st.metric("Fatal Collisions", f"{fatal_count:,}")
    with col3:
        st.metric("Peak Hour", peak_hour_label, help="Hour with the most collisions")
 
    st.subheader("About This Dataset")
 
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("**Columns in dataset**")
        col_info = pd.DataFrame({
            "Column": ["OCC_HOUR", "OCC_DOW", "OCC_MONTH", "OCC_YEAR",
                       "NEIGHBOURHOOD_158", "FATALITIES", "INJURY_COLLISIONS",
                       "FTR_COLLISIONS", "PD_COLLISIONS", "LAT_WGS84", "LONG_WGS84"],
            "Description": ["Hour of occurrence (0-23)", "Day of week",
                            "Month name", "Year",
                            "Neighbourhood name", "Fatality count (numeric)",
                            "Injury collision flag (YES/NO)", "Fail to remain flag (YES/NO)",
                            "Property damage flag (YES/NO)", "Latitude", "Longitude"]
        })
        st.dataframe(col_info, use_container_width=True, hide_index=True)
 
    with col_b:
        st.markdown("**Dataset summary**")
        years = sorted(df["OCC_YEAR"].dropna().unique()) if "OCC_YEAR" in df.columns else []
        st.write(f"- **Records:** {len(df):,}")
        st.write(f"- **Columns:** {len(df.columns)}")
        if years:
            st.write(f"- **Year range:** {int(min(years))} to {int(max(years))}")
        if NEIGHBOURHOOD_COL in df.columns:
            n_hoods = df[NEIGHBOURHOOD_COL].nunique()
            st.write(f"- **Neighbourhoods:** {n_hoods}")
 
        st.markdown("**Severity breakdown**")
        sev = collision_severity(df)
        if not sev.empty:
            for _, row in sev.iterrows():
                st.write(f"- **{row['severity']}:** {row['count']:,} ({row['percentage']}%)")
 
    st.write("---")
    st.info("Use the sidebar buttons to explore detailed analysis by hour and neighbourhood.")
 
 
# HOURLY ANALYSIS PAGE
elif page == "Hourly":
 
    st.title("Hourly Collision Analysis")
    st.write("Breakdown of when collisions happen across the 24-hour day.")
    
 
    hourly_df = collisions_by_hour(df)
 
    if hourly_df.empty:
        st.warning("OCC_HOUR column not found in dataset.")
        st.stop()
 
    peak_hour = get_peak_hour(df)
    quietest_hour = int(hourly_df.loc[hourly_df["count"].idxmin(), "hour"])
    total = hourly_df["count"].sum()
 
    # KPIs for this page
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Peak Hour", f"{peak_hour:02d}:00")
    with col2:
        peak_count = int(hourly_df.loc[hourly_df["hour"] == peak_hour, "count"].values[0])
        st.metric("Collisions at Peak Hour", f"{peak_count:,}")
    with col3:
        st.metric("Quietest Hour", f"{quietest_hour:02d}:00")
    with col4:
        quiet_count = int(hourly_df.loc[hourly_df["hour"] == quietest_hour, "count"].values[0])
        st.metric("Collisions at Quietest Hour", f"{quiet_count:,}")
 
    st.write("---")
 
    # collisions by hour bar chart
    st.subheader("Collisions by Hour of Day")
 
    color_map = {
        "Night": "#4a6fa5",
        "Morning": "#f4a261",
        "Afternoon": "#e76f51",
        "Evening": "#2a9d8f",
    }
    bar_colors = hourly_df["time_of_day"].map(color_map).fillna("steelblue")
 
    fig1, ax1 = plt.subplots(figsize=(12, 5))
    bars = ax1.bar(hourly_df["hour"], hourly_df["count"], color=bar_colors)
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Number of Collisions")
    ax1.set_title("Collisions by Hour of Day")
    ax1.set_xticks(range(0, 24))
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
 
    # legend for time of day colours
    from matplotlib.patches import Patch
    legend_patches = [Patch(color=c, label=l) for l, c in color_map.items()]
    ax1.legend(handles=legend_patches, loc="upper left")
 
    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)
 
    st.write("---")
 
    # time of day summary
    st.subheader("Collisions by Time of Day")
    st.write("Grouped into four time bands.")
 
    tod_df = hourly_df.groupby("time_of_day")["count"].sum().reset_index()
    tod_df.columns = ["time_of_day", "count"]
    tod_order = ["Morning", "Afternoon", "Evening", "Night"]
    tod_df["time_of_day"] = pd.Categorical(tod_df["time_of_day"], categories=tod_order, ordered=True)
    tod_df = tod_df.sort_values("time_of_day").reset_index(drop=True)
    tod_df["percentage"] = round(tod_df["count"] / tod_df["count"].sum() * 100, 2)
 
    col_chart, col_table = st.columns([1.5, 1])
 
    with col_chart:
        fig2, ax2 = plt.subplots(figsize=(7, 4))
        tod_colors = [color_map.get(t, "steelblue") for t in tod_df["time_of_day"]]
        ax2.bar(tod_df["time_of_day"], tod_df["count"], color=tod_colors)
        ax2.set_xlabel("Time of Day")
        ax2.set_ylabel("Number of Collisions")
        ax2.set_title("Total Collisions by Time of Day")
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)
 
    with col_table:
        st.write("")
        st.write("")
        st.dataframe(tod_df.rename(columns={
            "time_of_day": "Time of Day",
            "count": "Collisions",
            "percentage": "% Share"
        }), use_container_width=True, hide_index=True)
 
    st.write("---")
 
    # rush hour vs non rush hour
    st.subheader("Rush Hour vs Non-Rush Hour")
    st.write("Rush hours defined as 07:00-09:00 and 16:00-18:00.")
 
    rush_hours = [7, 8, 9, 16, 17, 18]
    rush_count = int(hourly_df[hourly_df["hour"].isin(rush_hours)]["count"].sum())
    non_rush_count = int(total) - rush_count
    rush_pct = round(rush_count / total * 100, 1)
    non_rush_pct = round(non_rush_count / total * 100, 1)
 
    col_r1, col_r2 = st.columns(2)
    with col_r1:
        st.metric("Rush Hour Collisions", f"{rush_count:,}", f"{rush_pct}% of total")
    with col_r2:
        st.metric("Non-Rush Hour Collisions", f"{non_rush_count:,}", f"{non_rush_pct}% of total")
 
    st.write("---")
 
    with st.expander("Show full hourly data table"):
        st.dataframe(hourly_df.rename(columns={
            "hour": "Hour",
            "count": "Collisions",
            "time_of_day": "Time of Day",
            "percentage": "% Share"
        }), use_container_width=True, hide_index=True)
 
 
# NEIGHBOURHOOD ANALYSIS PAGE
elif page == "Neighbourhood":
 
    st.title("Neighbourhood Analysis")
    st.write("Which neighbourhoods have the most collisions and how they compare.")
    
 
    hood_df = collisions_by_neighbourhood(df)
 
    if hood_df.empty:
        st.warning(f"Column {NEIGHBOURHOOD_COL} not found in dataset.")
        st.stop()
 
    total_hoods = len(hood_df)
    top1 = hood_df.iloc[0]
    bottom1 = hood_df.iloc[-1]
    avg_count = int(hood_df["count"].mean())
 
    # KPIs for this page
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Neighbourhoods Tracked", f"{total_hoods}")
    with col2:
        st.metric("Highest Risk", top1["neighbourhood"].split("(")[0].strip(), f"{top1['count']:,} collisions")
    with col3:
        st.metric("Lowest Risk", bottom1["neighbourhood"].split("(")[0].strip(), f"{bottom1['count']:,} collisions")
    with col4:
        st.metric("Avg per Neighbourhood", f"{avg_count:,}")
 
    st.write("---")
 
    # top N selector
    st.subheader("Top Neighbourhoods by Collision Count")
    top_n = st.slider("How many neighbourhoods to show", min_value=5, max_value=30, value=10, step=5)
 
    top = hood_df.head(top_n)
    top_flipped = top.iloc[::-1]
 
    fig3, ax3 = plt.subplots(figsize=(10, max(5, top_n * 0.4)))
    bars = ax3.barh(top_flipped["neighbourhood"], top_flipped["count"], color="tomato")
    ax3.set_xlabel("Number of Collisions")
    ax3.set_title(f"Top {top_n} Neighbourhoods by Collision Count")
    ax3.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
 
    # add count labels on bars
    for bar in bars:
        width = bar.get_width()
        ax3.text(width + 50, bar.get_y() + bar.get_height() / 2,
                 f"{int(width):,}", va="center", ha="left", fontsize=8)
 
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)
 
    st.write("---")
 
    # collision share - top 10 vs rest
    st.subheader("Top 10 vs Rest of City")
    st.write("How much of total collisions are concentrated in the top 10 neighbourhoods.")
 
    top10_count = int(hood_df.head(10)["count"].sum())
    rest_count = int(hood_df["count"].sum()) - top10_count
    total_hood_collisions = top10_count + rest_count
    top10_pct = round(top10_count / total_hood_collisions * 100, 1)
 
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        st.metric("Top 10 Neighbourhoods", f"{top10_count:,}", f"{top10_pct}% of all collisions")
    with col_p2:
        st.metric("Remaining Neighbourhoods", f"{rest_count:,}", f"{round(100 - top10_pct, 1)}% of all collisions")
 
    fig4, ax4 = plt.subplots(figsize=(5, 5))
    ax4.pie(
        [top10_count, rest_count],
        labels=["Top 10", "Rest of city"],
        colors=["tomato", "#ddd"],
        autopct="%1.1f%%",
        startangle=90
    )
    ax4.set_title("Share of Collisions - Top 10 vs Rest")
    st.pyplot(fig4)
    plt.close(fig4)
 
    st.write("---")
 
    # distribution of collision counts across all neighbourhoods
    st.subheader("Distribution of Collision Counts Across All Neighbourhoods")
    st.write("Shows how evenly or unevenly collisions are spread across the city.")
 
    fig5, ax5 = plt.subplots(figsize=(10, 4))
    ax5.hist(hood_df["count"], bins=30, color="steelblue", edgecolor="white")
    ax5.set_xlabel("Number of Collisions")
    ax5.set_ylabel("Number of Neighbourhoods")
    ax5.set_title("Distribution of Collisions per Neighbourhood")
    ax5.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    fig5.tight_layout()
    st.pyplot(fig5)
    plt.close(fig5)
 
    st.write("---")
 
    with st.expander("Show full neighbourhood data table"):
        st.dataframe(hood_df.rename(columns={
            "neighbourhood": "Neighbourhood",
            "count": "Collisions",
            "percentage": "% Share",
            "rank": "Rank"
        }), use_container_width=True, hide_index=True)
