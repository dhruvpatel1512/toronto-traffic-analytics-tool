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
from src.severity_analysis import fatal_collisions, collision_severity
from src.road_user import collisions_by_road_user, vulnerable_road_users, vulnerable_user_summary
from src.time_trends import collisions_by_day, get_busiest_day, get_safest_day, weekend_weekday_split, average_per_day_type, top_3_dangerous_days
from src.monthly_trends import monthly_trends, get_busiest_month, get_quietest_month, worst_year, best_year, top_3_worst_months, average_collisions_per_month
from src.danger_zones import top_danger_zones
from src.risk_index import risk_index, pedestrian_risk, cyclist_risk, vulnerable_user_risk, yoy_risk_trend, worst_best_year, top_3_vulnerable_years


st.set_page_config(
    page_title="Toronto Traffic Collisions",
    layout="wide"
)
 
 
# track which page the user is on
if "page" not in st.session_state:
    st.session_state.page = "Home"
 
 
# sidebar navigation using buttons

st.sidebar.title("Toronto Traffic Collision Analytics")
st.sidebar.header("Navigation")


 
nav_items = {
    "Home": "Home",
    "Hourly Analysis": "Hourly",
    "Time Trends": "TimeTrends",
    "Neighbourhood Analysis": "Neighbourhood",
    "Road User Analysis": "RoadUsers",
    "Severity Analysis": "Severity",
    "Danger Zones": "DangerZones",
    "Risk Index": "RiskIndex"
}
 
for label, page_name in nav_items.items():
    if st.sidebar.button(label, use_container_width=True):
        st.session_state.page = page_name
 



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
    
    st.title("Toronto Traffic Collision Analytics")
    st.write("This dashboard analyzes collision patterns across Toronto using city open data (2014 to 2025).")
 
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
    median_count = int(hood_df["count"].median())
    above_avg = int((hood_df["count"] > avg_count).sum())
 
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Neighbourhoods", f"{total_hoods}")
    with col2:
        st.metric("Highest Risk", top1["neighbourhood"].split("(")[0].strip(), f"{top1['count']:,}")
    with col3:
        st.metric("Lowest Risk", bottom1["neighbourhood"].split("(")[0].strip(), f"{bottom1['count']:,}")
    with col4:
        st.metric("Average", f"{avg_count:,}")
    with col5:
        st.metric("Above Average", f"{above_avg}", f"out of {total_hoods}")
 
    st.subheader("Top Neighbourhoods by Collision Count")
    top_n = st.slider("How many neighbourhoods to show", min_value=5, max_value=30, value=10, step=5)
 
    top = hood_df.head(top_n).copy()
    top_flipped = top.iloc[::-1]
 
    fig3, ax3 = plt.subplots(figsize=(10, max(5, top_n * 0.4)))
    bars = ax3.barh(top_flipped["neighbourhood"], top_flipped["count"], color="tomato")
    ax3.set_xlabel("Number of Collisions")
    ax3.set_title(f"Top {top_n} Neighbourhoods by Collision Count")
    ax3.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for bar in bars:
        width = bar.get_width()
        ax3.text(width + 50, bar.get_y() + bar.get_height() / 2,
                 f"{int(width):,}", va="center", ha="left", fontsize=8)
    fig3.tight_layout()
    st.pyplot(fig3)
    plt.close(fig3)
 
    st.subheader("Collision Share - Top 10 vs Rest of City")
 
    top10_count = int(hood_df.head(10)["count"].sum())
    rest_count = int(hood_df["count"].sum()) - top10_count
    total_hood_collisions = top10_count + rest_count
    top10_pct = round(top10_count / total_hood_collisions * 100, 1)
 
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        st.metric("Top 10 Total", f"{top10_count:,}", f"{top10_pct}%")
    with col_s2:
        st.metric("Remaining Neighbourhoods", f"{rest_count:,}", f"{round(100 - top10_pct, 1)}%")
    with col_s3:
        st.metric("Median Collisions", f"{median_count:,}")
 
    # small pie + histogram side by side
    col_pie_col, col_hist = st.columns([0.4, 1])
 
    with col_pie_col:
        fig4, ax4 = plt.subplots(figsize=(3, 3))
        ax4.pie(
            [top10_count, rest_count],
            labels=["Top 10", "Rest"],
            colors=["tomato", "#ddd"],
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 8}
        )
        ax4.set_title("Top 10 vs Rest", fontsize=9)
        fig4.tight_layout()
        st.pyplot(fig4)
        plt.close(fig4)
 
    with col_hist:
        fig5, ax5 = plt.subplots(figsize=(7, 3))
        ax5.hist(hood_df["count"], bins=30, color="steelblue", edgecolor="white")
        ax5.axvline(avg_count, color="orange", linestyle="--", linewidth=1.5, label=f"Avg: {avg_count:,}")
        ax5.axvline(median_count, color="green", linestyle="--", linewidth=1.5, label=f"Median: {median_count:,}")
        ax5.set_xlabel("Collisions")
        ax5.set_ylabel("Number of Neighbourhoods")
        ax5.set_title("Distribution of Collisions per Neighbourhood")
        ax5.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
        ax5.legend(fontsize=8)
        fig5.tight_layout()
        st.pyplot(fig5)
        plt.close(fig5)
 
    st.subheader("Year-over-Year Trend for Top 3 Neighbourhoods")
 
    if "OCC_YEAR" in df.columns and NEIGHBOURHOOD_COL in df.columns:
        top3_names = hood_df.head(3)["neighbourhood"].tolist()
        orig_vals = df[NEIGHBOURHOOD_COL].dropna().unique()
        matched = [n for n in orig_vals if any(n in t or t in n for t in top3_names)][:3]
 
        if matched:
            fig_yoy, ax_yoy = plt.subplots(figsize=(10, 3.5))
            yoy_colors = ["tomato", "#4a6fa5", "#2a9d8f"]
            for i, hood in enumerate(matched):
                sub = df[df[NEIGHBOURHOOD_COL] == hood].groupby("OCC_YEAR").size().reset_index(name="count")
                sub = sub.sort_values("OCC_YEAR")
                ax_yoy.plot(sub["OCC_YEAR"].astype(int), sub["count"],
                            marker="o", label=hood, color=yoy_colors[i],
                            linewidth=1.8, markersize=4)
            ax_yoy.set_xlabel("Year")
            ax_yoy.set_ylabel("Collisions")
            ax_yoy.set_title("Annual Collisions - Top 3 Neighbourhoods")
            ax_yoy.legend(fontsize=7)
            ax_yoy.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig_yoy.tight_layout()
            st.pyplot(fig_yoy)
            plt.close(fig_yoy)
 
    st.subheader("Top 5 vs Bottom 5 Comparison")
 
    top5_n = hood_df.head(5)[["neighbourhood", "count", "percentage"]].copy()
    bot5_n = hood_df.tail(5)[["neighbourhood", "count", "percentage"]].copy()
    top5_n.columns = ["Neighbourhood", "Collisions", "% Share"]
    bot5_n.columns = ["Neighbourhood", "Collisions", "% Share"]
 
    col_t5, col_b5 = st.columns(2)
    with col_t5:
        st.markdown("**Top 5 Most Dangerous**")
        st.dataframe(top5_n, use_container_width=True, hide_index=True)
    with col_b5:
        st.markdown("**5 Safest Neighbourhoods**")
        st.dataframe(bot5_n, use_container_width=True, hide_index=True)
 
    with st.expander("Show full neighbourhood data table"):
        st.dataframe(hood_df.rename(columns={
            "neighbourhood": "Neighbourhood",
            "count": "Collisions",
            "percentage": "% Share",
            "rank": "Rank"
        }), use_container_width=True, hide_index=True)
 
 
# SEVERITY ANALYSIS PAGE
elif page == "Severity":
 
    st.title("Severity Analysis")
    st.write("How serious are the collisions? Breakdown by severity, fatal trends, and patterns by time.")
 
    sev_df = collision_severity(df)
    fatal_df = fatal_collisions(df)
 
    total = len(df)
    fatal_count = len(fatal_df)
    fatal_pct = round(fatal_count / total * 100, 2) if total > 0 else 0
    non_fatal = total - fatal_count
 
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Collisions", f"{total:,}")
    with col2:
        st.metric("Fatal Collisions", f"{fatal_count:,}")
    with col3:
        st.metric("Fatal Rate", f"{fatal_pct}%")
    with col4:
        st.metric("Non-Fatal Collisions", f"{non_fatal:,}")
 
    st.subheader("Severity Breakdown")
 
    if not sev_df.empty:
        sev_colors = ["#e63946", "#f4a261", "#2a9d8f", "#a8dadc"]
 
        col_bar, col_pie, col_tbl = st.columns([1.4, 0.65, 0.95])
 
        with col_bar:
            fig1, ax1 = plt.subplots(figsize=(6, 3.5))
            bars = ax1.bar(sev_df["severity"], sev_df["count"], color=sev_colors[:len(sev_df)])
            for bar in bars:
                h = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 100,
                         f"{int(h):,}", ha="center", va="bottom", fontsize=8)
            ax1.set_xlabel("Severity")
            ax1.set_ylabel("Collisions")
            ax1.set_title("Collisions by Severity")
            ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig1.tight_layout()
            st.pyplot(fig1)
            plt.close(fig1)
 
        with col_pie:
            fig2, ax2 = plt.subplots(figsize=(2.8, 2.8))
            ax2.pie(
                sev_df["count"],
                labels=sev_df["severity"],
                autopct="%1.0f%%",
                colors=sev_colors[:len(sev_df)],
                startangle=140,
                textprops={"fontsize": 7}
            )
            ax2.set_title("Share", fontsize=9)
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)
 
        with col_tbl:
            st.write("")
            st.dataframe(sev_df.rename(columns={
                "severity": "Severity",
                "count": "Collisions",
                "percentage": "% Share"
            }), use_container_width=True, hide_index=True)
 
    st.subheader("Fatal Collisions per Year")
 
    if "OCC_YEAR" in fatal_df.columns and not fatal_df.empty:
        yearly_fatal = fatal_df.groupby("OCC_YEAR").size().reset_index(name="fatal_count")
        yearly_fatal = yearly_fatal.sort_values("OCC_YEAR")
        yearly_fatal["OCC_YEAR"] = yearly_fatal["OCC_YEAR"].astype(int)
 
        worst_fatal_yr = yearly_fatal.loc[yearly_fatal["fatal_count"].idxmax()]
        best_fatal_yr = yearly_fatal.loc[yearly_fatal["fatal_count"].idxmin()]
        avg_fatal = int(yearly_fatal["fatal_count"].mean())
 
        col_fl, col_fr = st.columns([1.5, 1])
 
        with col_fl:
            fig3, ax3 = plt.subplots(figsize=(8, 3.5))
            ax3.plot(yearly_fatal["OCC_YEAR"], yearly_fatal["fatal_count"],
                     marker="o", color="#e63946", linewidth=2, markersize=5)
            ax3.fill_between(yearly_fatal["OCC_YEAR"], yearly_fatal["fatal_count"],
                             alpha=0.15, color="#e63946")
            ax3.set_xlabel("Year")
            ax3.set_ylabel("Fatal Collisions")
            ax3.set_title("Fatal Collisions per Year")
            ax3.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig3.tight_layout()
            st.pyplot(fig3)
            plt.close(fig3)
 
        with col_fr:
            st.markdown("**Year Summary**")
            st.metric("Deadliest Year", str(int(worst_fatal_yr["OCC_YEAR"])),
                      f"{int(worst_fatal_yr['fatal_count']):,} fatalities")
            st.metric("Safest Year", str(int(best_fatal_yr["OCC_YEAR"])),
                      f"{int(best_fatal_yr['fatal_count']):,} fatalities")
            st.metric("Avg Fatalities per Year", f"{avg_fatal:,}")
 
    st.subheader("Severity by Hour of Day")
 
    if "OCC_HOUR" in df.columns:
        sev_flags = [c for c in ["INJURY_COLLISIONS", "FTR_COLLISIONS", "PD_COLLISIONS"] if c in df.columns]
        if sev_flags:
            fig_sh, ax_sh = plt.subplots(figsize=(12, 3.5))
            sh_colors = ["#e63946", "#f4a261", "#2a9d8f"]
            for i, col in enumerate(sev_flags):
                sub = df[df[col].astype(str).str.upper() == "YES"]
                grouped = sub.groupby("OCC_HOUR").size().reset_index(name="count")
                ax_sh.plot(grouped["OCC_HOUR"], grouped["count"],
                           label=col.replace("_COLLISIONS", "").replace("_", " ").title(),
                           color=sh_colors[i], linewidth=1.8, marker="o", markersize=3)
            ax_sh.set_xlabel("Hour of Day")
            ax_sh.set_ylabel("Collisions")
            ax_sh.set_xticks(range(0, 24))
            ax_sh.set_title("Collision Type by Hour of Day")
            ax_sh.legend(fontsize=8)
            ax_sh.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig_sh.tight_layout()
            st.pyplot(fig_sh)
            plt.close(fig_sh)
 
    st.subheader("Severity by Day of Week")
 
    if "OCC_DOW" in df.columns:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        sev_flags = [c for c in ["INJURY_COLLISIONS", "FTR_COLLISIONS", "PD_COLLISIONS"] if c in df.columns]
        if sev_flags:
            fig_sd, ax_sd = plt.subplots(figsize=(10, 3.5))
            sd_colors = ["#e63946", "#f4a261", "#2a9d8f"]
            for i, col in enumerate(sev_flags):
                sub = df[df[col].astype(str).str.upper() == "YES"]
                grouped = sub.groupby("OCC_DOW").size().reset_index(name="count")
                grouped["OCC_DOW"] = pd.Categorical(grouped["OCC_DOW"],
                                                     categories=day_order, ordered=True)
                grouped = grouped.sort_values("OCC_DOW")
                ax_sd.plot(grouped["OCC_DOW"], grouped["count"],
                           label=col.replace("_COLLISIONS", "").replace("_", " ").title(),
                           color=sd_colors[i], linewidth=1.8, marker="o", markersize=5)
            ax_sd.set_xlabel("Day of Week")
            ax_sd.set_ylabel("Collisions")
            ax_sd.set_title("Collision Type by Day of Week")
            ax_sd.legend(fontsize=8)
            ax_sd.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig_sd.tight_layout()
            st.pyplot(fig_sd)
            plt.close(fig_sd)
 
    with st.expander("Show fatal collision records (first 50)"):
        st.dataframe(fatal_df.head(50), use_container_width=True)
 
 
# ROAD USERS PAGE
elif page == "RoadUsers":
 
    st.title("Road User Analysis")
    st.write("Who is involved in collisions? Breakdown by road user type with focus on vulnerable users.")
 
    user_df = collisions_by_road_user(df)
    vuln_df = vulnerable_road_users(df)
    vuln_summary = vulnerable_user_summary(df)
 
    total = len(df)
    vuln_count = len(vuln_df)
    vuln_pct = round(vuln_count / total * 100, 1) if total > 0 else 0
    non_vuln = total - vuln_count
 
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Collisions", f"{total:,}")
    with col2:
        st.metric("Vulnerable User Incidents", f"{vuln_count:,}")
    with col3:
        st.metric("Vulnerable User Rate", f"{vuln_pct}%")
    with col4:
        st.metric("Non-Vulnerable Incidents", f"{non_vuln:,}")
 
    st.subheader("Collisions by Road User Type")
 
    if not user_df.empty:
        user_colors = ["#4a6fa5", "#e76f51", "#2a9d8f", "#f4a261", "#a8dadc"]
 
        col_bar, col_pie, col_tbl = st.columns([1.4, 0.65, 0.95])
 
        with col_bar:
            fig1, ax1 = plt.subplots(figsize=(6, 3.5))
            bars = ax1.bar(user_df["road_user_type"], user_df["count"],
                           color=user_colors[:len(user_df)])
            for bar in bars:
                h = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 100,
                         f"{int(h):,}", ha="center", va="bottom", fontsize=8)
            ax1.set_xlabel("Road User Type")
            ax1.set_ylabel("Collisions")
            ax1.set_title("Collisions by Road User Type")
            ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig1.tight_layout()
            st.pyplot(fig1)
            plt.close(fig1)
 
        with col_pie:
            fig2, ax2 = plt.subplots(figsize=(3.8, 3.8))
            ax2.pie(
                user_df["count"],
                labels=user_df["road_user_type"],
                autopct="%1.0f%%",
                colors=user_colors[:len(user_df)],
                startangle=140,
                textprops={"fontsize": 7}
            )
            ax2.set_title("Share", fontsize=9)
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)
 
        with col_tbl:
            st.write("")
            st.dataframe(user_df.rename(columns={
                "road_user_type": "Road User",
                "count": "Collisions",
                "percentage": "% Share"
            }), use_container_width=True, hide_index=True)
 

 
    st.subheader("Vulnerable vs Non-Vulnerable by Hour")
    st.write("Stacked view of when vulnerable user collisions happen vs all others.")
 
    if "OCC_HOUR" in df.columns and not vuln_df.empty:
        vuln_by_hour = vuln_df.groupby("OCC_HOUR").size().reset_index(name="vuln_count")
        all_by_hour = df.groupby("OCC_HOUR").size().reset_index(name="total_count")
        merged_hour = all_by_hour.merge(vuln_by_hour, on="OCC_HOUR", how="left").fillna(0)
        merged_hour["non_vuln"] = merged_hour["total_count"] - merged_hour["vuln_count"]
 
        fig_vh, ax_vh = plt.subplots(figsize=(12, 3.5))
        ax_vh.bar(merged_hour["OCC_HOUR"], merged_hour["non_vuln"],
                  label="Other", color="#4a6fa5")
        ax_vh.bar(merged_hour["OCC_HOUR"], merged_hour["vuln_count"],
                  bottom=merged_hour["non_vuln"], label="Vulnerable Users", color="#e63946")
        ax_vh.set_xlabel("Hour of Day")
        ax_vh.set_ylabel("Collisions")
        ax_vh.set_title("Vulnerable vs Non-Vulnerable Collisions by Hour")
        ax_vh.set_xticks(range(0, 24))
        ax_vh.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
        ax_vh.legend(fontsize=8)
        fig_vh.tight_layout()
        st.pyplot(fig_vh)
        plt.close(fig_vh)
 
    st.subheader("Vulnerable Road User Summary")
 
    if not vuln_summary.empty:
        st.dataframe(vuln_summary.rename(columns={
            "road_user_type": "User Type",
            "count": "Collisions",
            "percentage": "% of All Collisions"
        }), use_container_width=True, hide_index=True)
    else:
        st.info("No vulnerable user summary available.")
 
    with st.expander("Show vulnerable user raw records (first 50)"):
        st.dataframe(vuln_df.head(50), use_container_width=True)
 
 
# TIME TRENDS PAGE
elif page == "TimeTrends":

    st.title("Time Trends")
    st.write("Collisions by day of week, monthly patterns, and seasonal breakdown.")

    day_df = collisions_by_day(df)
    monthly_df = monthly_trends(df)

    busiest_day, busiest_day_count = get_busiest_day(df)
    safest_day, safest_day_count = get_safest_day(df)
    worst_yr, worst_yr_count = worst_year(df)
    best_yr, best_yr_count = best_year(df)
    avg_month = average_collisions_per_month(df)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric("Busiest Day", busiest_day, f"{busiest_day_count:,} collisions")
    with col2:
        st.metric("Safest Day", safest_day, f"{safest_day_count:,} collisions")
    with col3:
        st.metric("Worst Year", str(int(worst_yr)), f"{worst_yr_count:,} collisions")
    with col4:
        st.metric("Best Year", str(int(best_yr)), f"{best_yr_count:,} collisions")
    with col5:
        st.metric("Avg per Month", f"{avg_month:,}")

    st.subheader("Collisions by Day of Week")

    if not day_df.empty:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        day_df["day"] = pd.Categorical(day_df["day"], categories=day_order, ordered=True)
        day_df = day_df.sort_values("day").reset_index(drop=True)

        col_dl, col_dr = st.columns([1.5, 1])

        with col_dl:
            fig1, ax1 = plt.subplots(figsize=(8, 3.5))
            d_colors = ["#e76f51" if d in ["Saturday", "Sunday"] else "#4a6fa5"
                        for d in day_df["day"]]
            ax1.bar(day_df["day"], day_df["count"], color=d_colors)
            ax1.set_xlabel("Day of Week")
            ax1.set_ylabel("Collisions")
            ax1.set_title("Collisions by Day  (orange = weekend)")
            ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig1.tight_layout()
            st.pyplot(fig1)
            plt.close(fig1)

        with col_dr:
            st.write("")
            st.dataframe(day_df.rename(columns={
                "day": "Day",
                "count": "Collisions",
                "percentage": "% Share"
            }), use_container_width=True, hide_index=True)

    st.subheader("Weekday vs Weekend")

    split = weekend_weekday_split(df)
    avgs = average_per_day_type(df)

    col_a, col_b, col_c, col_d = st.columns(4)
    with col_a:
        st.metric("Weekday Collisions", f"{split['weekday_count']:,}", f"{split['weekday_pct']}%")
    with col_b:
        st.metric("Weekend Collisions", f"{split['weekend_count']:,}", f"{split['weekend_pct']}%")
    with col_c:
        st.metric("Avg per Weekday", f"{avgs['avg_weekday']:,}")
    with col_d:
        st.metric("Avg per Weekend Day", f"{avgs['avg_weekend_day']:,}")

    st.subheader("Top 3 Most Dangerous Days")
    top3 = top_3_dangerous_days(df)
    if not top3.empty:
        st.dataframe(top3, use_container_width=True, hide_index=True)

    st.subheader("Seasonal Analysis")
    st.write("Spring = Mar-May   |   Summer = Jun-Aug   |   Fall = Sep-Nov   |   Winter = Dec-Feb")

    if "OCC_MONTH" in df.columns:
        month_num_map = {
            "January": 1, "February": 2, "March": 3, "April": 4,
            "May": 5, "June": 6, "July": 7, "August": 8,
            "September": 9, "October": 10, "November": 11, "December": 12
        }
        df_season = df.copy()
        if df_season["OCC_MONTH"].dtype == object:
            df_season["month_num"] = df_season["OCC_MONTH"].map(month_num_map)
        else:
            df_season["month_num"] = df_season["OCC_MONTH"]

        def get_season(m):
            if m in [3, 4, 5]:
                return "Spring"
            elif m in [6, 7, 8]:
                return "Summer"
            elif m in [9, 10, 11]:
                return "Fall"
            else:
                return "Winter"

        df_season["season"] = df_season["month_num"].apply(get_season)
        season_counts = df_season.groupby("season").size().reset_index(name="count")
        season_order = ["Spring", "Summer", "Fall", "Winter"]
        season_counts["season"] = pd.Categorical(season_counts["season"],
                                                  categories=season_order, ordered=True)
        season_counts = season_counts.sort_values("season")
        season_counts["percentage"] = round(
            season_counts["count"] / season_counts["count"].sum() * 100, 1)
        season_colors = ["#2a9d8f", "#f4a261", "#e76f51", "#4a6fa5"]

        col_sc, col_sp, col_st = st.columns([1.3, 0.65, 0.95])

        with col_sc:
            fig_s, ax_s = plt.subplots(figsize=(6, 3))
            ax_s.bar(season_counts["season"], season_counts["count"], color=season_colors)
            ax_s.set_xlabel("Season")
            ax_s.set_ylabel("Collisions")
            ax_s.set_title("Collisions by Season")
            ax_s.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
            fig_s.tight_layout()
            st.pyplot(fig_s)
            plt.close(fig_s)

        with col_sp:
            fig_sp, ax_sp = plt.subplots(figsize=(2.8, 2.8))
            ax_sp.pie(
                season_counts["count"],
                labels=season_counts["season"],
                autopct="%1.0f%%",
                colors=season_colors,
                startangle=90,
                textprops={"fontsize": 7}
            )
            ax_sp.set_title("Share", fontsize=9)
            fig_sp.tight_layout()
            st.pyplot(fig_sp)
            plt.close(fig_sp)

        with col_st:
            st.write("")
            st.dataframe(season_counts.rename(columns={
                "season": "Season",
                "count": "Collisions",
                "percentage": "% Share"
            }), use_container_width=True, hide_index=True)

    st.subheader("Monthly Collision Trends Over Time")

    if not monthly_df.empty:
        fig2, ax2 = plt.subplots(figsize=(14, 4))
        ax2.plot(range(len(monthly_df)), monthly_df["collision_count"], color="#4a6fa5", linewidth=1.5)
        ax2.fill_between(range(len(monthly_df)), monthly_df["collision_count"], alpha=0.1, color="#4a6fa5")
        ax2.set_title("Monthly Collision Counts Over Time")
        ax2.set_ylabel("Collisions")
        ax2.set_xlabel("Year-Month")
        ax2.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))

        if "year" in monthly_df.columns:
            tick_positions = []
            tick_labels = []
            last_year = None
            for i, row in monthly_df.iterrows():
                yr = int(row["year"])
                if yr != last_year:
                    pos = monthly_df.index.get_loc(i)
                    tick_positions.append(pos)
                    tick_labels.append(str(yr))
                    last_year = yr
            ax2.set_xticks(tick_positions)
            ax2.set_xticklabels(tick_labels, rotation=45)

        fig2.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

    busiest_month, busiest_month_count = get_busiest_month(df)
    quietest_month, quietest_month_count = get_quietest_month(df)

    col_m1, col_m2 = st.columns(2)
    with col_m1:
        st.metric("Busiest Month Number", str(int(busiest_month)),
                  f"{busiest_month_count:,} total collisions")
    with col_m2:
        st.metric("Quietest Month Number", str(int(quietest_month)),
                  f"{quietest_month_count:,} total collisions")

    st.subheader("Top 3 Worst Year-Month Combinations")
    top3_months = top_3_worst_months(df)
    if not top3_months.empty:
        st.dataframe(top3_months, use_container_width=True, hide_index=True)

    with st.expander("Show full monthly data table"):
        st.dataframe(monthly_df, use_container_width=True, hide_index=True) 
 
# DANGER ZONES PAGE
elif page == "DangerZones":
 
    st.title("Top Danger Zones")
    st.write("Locations with the highest number of recorded collisions.")
 
    top_n_zones = st.slider("Number of danger zones to show", min_value=5, max_value=25, value=10, step=5)
    
    if "LAT_WGS84" in df.columns and "LATITUDE" not in df.columns:
        df = df.rename(columns={"LAT_WGS84": "LATITUDE", "LONG_WGS84": "LONGITUDE"})

    zones_df = top_danger_zones(df, top_n=top_n_zones)
 
    if zones_df.empty:
        st.warning("No location data available. Make sure LATITUDE and LONGITUDE columns exist.")
        st.stop()
 
    count_col = "count" if "count" in zones_df.columns else zones_df.columns[-1]
    label_col = "location" if "location" in zones_df.columns else zones_df.columns[0]
 
    total_zone_collisions = int(zones_df[count_col].sum())
    top_zone_count = int(zones_df.iloc[0][count_col])
    avg_zone = int(zones_df[count_col].mean())
    zone_share_pct = round(total_zone_collisions / len(df) * 100, 1)
 
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(f"Top {top_n_zones} Zones Total", f"{total_zone_collisions:,}")
    with col2:
        st.metric("Highest Single Zone", f"{top_zone_count:,}")
    with col3:
        st.metric("Avg per Zone", f"{avg_zone:,}")
    with col4:
        st.metric("Share of All Collisions", f"{zone_share_pct}%")
 
    st.subheader(f"Top {top_n_zones} Danger Zones")
 
    zones_flipped = zones_df.iloc[::-1]
 
    fig1, ax1 = plt.subplots(figsize=(10, max(5, top_n_zones * 0.45)))
    bars = ax1.barh(zones_flipped[label_col].astype(str), zones_flipped[count_col], color="#e63946")
    ax1.set_xlabel("Number of Collisions")
    ax1.set_ylabel("Danger Zone (latitude vise)")
    ax1.set_title(f"Top {top_n_zones} Danger Zones")
    ax1.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))
    for bar in bars:
        width = bar.get_width()
        ax1.text(width + 2, bar.get_y() + bar.get_height() / 2,
                 f"{int(width):,}", va="center", ha="left", fontsize=8)
    fig1.tight_layout()
    st.pyplot(fig1)
    plt.close(fig1)
 
    lat_col = None
    lon_col = None
    for c in zones_df.columns:
        if c.upper() in ["LATITUDE", "LAT_WGS84", "LAT"]:
            lat_col = c
        if c.upper() in ["LONGITUDE", "LONG_WGS84", "LON", "LNG"]:
            lon_col = c

    if lat_col and lon_col:
        st.subheader("Map of Top Danger Zones")
        map_df = zones_df[[lat_col, lon_col]].dropna()
        map_df = map_df.rename(columns={lat_col: "lat", lon_col: "lon"})
        map_df = map_df[(map_df["lat"] != 0) & (map_df["lon"] != 0)]
        if not map_df.empty:
            st.map(map_df)
        else:
            st.info("No valid coordinates after filtering zeros.")
    else:
        st.info("No coordinate columns found in danger zones data.")
        st.write("Columns available:", zones_df.columns.tolist())
 

    st.subheader("Collision Gap Between Top Zones")
    st.write("How each zone compares against the #1 zone.")
 
    gap_df = zones_df[[label_col, count_col]].copy()
    gap_df["gap_from_top"] = int(zones_df.iloc[0][count_col]) - gap_df[count_col]
    gap_df["pct_of_top"] = round(gap_df[count_col] / int(zones_df.iloc[0][count_col]) * 100, 1)
    gap_df.columns = ["Zone", "Collisions", "Gap from #1", "% of #1 Zone"]
    st.dataframe(gap_df, use_container_width=True, hide_index=True)

    if "OCC_YEAR" in df.columns and "LATITUDE" in df.columns:
        top_lat = zones_df.iloc[0]["LATITUDE"] if "LATITUDE" in zones_df.columns else None
        top_lon = zones_df.iloc[0]["LONGITUDE"] if "LONGITUDE" in zones_df.columns else None
 
        if top_lat is not None:
            zone_rows = df[(df["LATITUDE"] == top_lat) & (df["LONGITUDE"] == top_lon)]
            yearly_all = df.groupby("OCC_YEAR").size().reset_index(name="total")
 
            if not zone_rows.empty:
                yearly_zone = zone_rows.groupby("OCC_YEAR").size().reset_index(name="zone_count")
                merged_z = yearly_all.merge(yearly_zone, on="OCC_YEAR", how="left").fillna(0)
                merged_z["zone_pct"] = round(merged_z["zone_count"] / merged_z["total"] * 100, 2)
                merged_z["OCC_YEAR"] = merged_z["OCC_YEAR"].astype(int)
 
                fig_zy, ax_zy = plt.subplots(figsize=(10, 3))
                ax_zy.plot(merged_z["OCC_YEAR"], merged_z["zone_pct"],
                           marker="o", color="#e63946", linewidth=1.8, markersize=4)
                ax_zy.set_xlabel("Year")
                ax_zy.set_ylabel("% of City Collisions")
                ax_zy.set_title()
                fig_zy.tight_layout()
                st.pyplot(fig_zy)
                plt.close(fig_zy)
            else:
                st.info("Not enough data to compute year trend for top zone.")
 
    st.subheader("Full Danger Zone Data")
    st.dataframe(zones_df, use_container_width=True, hide_index=True)
 
 
# RISK INDEX PAGE
elif page == "RiskIndex":
 
    st.title("Pedestrian and Cyclist Risk Index")
    st.write("Risk scores for road user types, year-over-year trends, and comparisons between vulnerable and non-vulnerable users.")
 
    risk_df       = risk_index(df)
    ped_msg       = pedestrian_risk(df)
    cyc_msg       = cyclist_risk(df)
    vuln_combined = vulnerable_user_risk(df)
    trend_df      = yoy_risk_trend(df)
 
    # summary messages
    col1, col2 = st.columns(2)
    with col1:
        st.info(ped_msg)
    with col2:
        st.info(cyc_msg)
 
    st.write("---")
 
    # risk index bar + pie + table
    st.subheader("Risk Index by Road User Type")
    st.write("Risk score = collisions involving user type / total collisions")
 
    if not risk_df.empty:
        user_col_r = risk_df.columns[0]
 
        # find the risk score column safely
        score_col = None
        for c in risk_df.columns:
            if "risk" in c.lower() or "score" in c.lower():
                score_col = c
                break
        if score_col is None:
            score_col = risk_df.columns[-1]
 
        risk_colors = [
            "#e63946" if "PEDESTRIAN" in str(r).upper() or "BICYCLE" in str(r).upper()
            else "#4a6fa5"
            for r in risk_df[user_col_r]
        ]
 
        col_bar, col_pie, col_tbl = st.columns([1.4, 0.65, 0.95])
 
        with col_bar:
            fig1, ax1 = plt.subplots(figsize=(6, 3.5))
            bars = ax1.bar(
                risk_df[user_col_r].astype(str),
                risk_df[score_col],
                color=risk_colors
            )
            for bar in bars:
                h = bar.get_height()
                ax1.text(
                    bar.get_x() + bar.get_width() / 2,
                    h + 0.0005,
                    f"{h:.4f}",
                    ha="center", va="bottom", fontsize=8
                )
            ax1.set_xlabel("Road User Type")
            ax1.set_ylabel("Risk Score")
            ax1.set_title("Risk Index by Road User Type")
            fig1.tight_layout()
            st.pyplot(fig1)
            plt.close(fig1)
 
        with col_pie:
            fig_rp, ax_rp = plt.subplots(figsize=(2.8, 2.8))
            ax_rp.pie(
                risk_df[score_col],
                labels=risk_df[user_col_r].astype(str),
                autopct="%1.0f%%",
                colors=risk_colors,
                startangle=140,
                textprops={"fontsize": 7}
            )
            ax_rp.set_title("Share", fontsize=9)
            fig_rp.tight_layout()
            st.pyplot(fig_rp)
            plt.close(fig_rp)
 
        with col_tbl:
            st.write("")
            st.dataframe(risk_df, use_container_width=True, hide_index=True)
 
    st.write("---")
 
    # KPI metrics
    st.subheader("Vulnerable vs Automobile Risk Scores")
 
    if not risk_df.empty:
        def get_risk_score(label):
            row = risk_df[risk_df[user_col_r].astype(str).str.upper() == label.upper()]
            if not row.empty:
                return f"{float(row[score_col].values[0]):.4f}"
            return "N/A"
 
        col_va1, col_va2, col_va3 = st.columns(3)
        with col_va1:
            st.metric("Pedestrian Risk Score", get_risk_score("PEDESTRIAN"))
        with col_va2:
            st.metric("Cyclist Risk Score", get_risk_score("BICYCLE"))
        with col_va3:
            st.metric("Automobile Risk Score", get_risk_score("AUTOMOBILE"))
 
    st.write("---")
 
    st.subheader("Vulnerable User Combined Risk")
 
    if not vuln_combined.empty:
        st.dataframe(vuln_combined, use_container_width=True, hide_index=True)
    else:
        st.info("No vulnerable user combined risk data available.")
 
    st.write("---")
 
    trend_wide = pd.DataFrame()
 
    if not trend_df.empty:
        cols_upper = [c.upper() for c in trend_df.columns]
 
        if "USER_TYPE" in cols_upper:
            
            year_col      = trend_df.columns[cols_upper.index("YEAR")]
            usertype_col  = trend_df.columns[cols_upper.index("USER_TYPE")]
 
            rs_col = None
            for c in trend_df.columns:
                if "risk" in c.lower() or "score" in c.lower():
                    rs_col = c
                    break
            if rs_col is None:
                rs_col = trend_df.columns[-1]
 
            trend_wide = trend_df.pivot_table(
                index=year_col,
                columns=usertype_col,
                values=rs_col
            ).reset_index()

            trend_wide.columns.name = None
            trend_wide.columns = [str(c).upper() for c in trend_wide.columns]
            trend_wide = trend_wide.rename(columns={year_col.upper(): "year"})
 
        else:
            trend_wide = trend_df.copy()
            trend_wide.columns = [str(c).upper() for c in trend_wide.columns]
            if "YEAR" in trend_wide.columns:
                trend_wide = trend_wide.rename(columns={"YEAR": "year"})
 
    st.subheader("Year-over-Year Risk Trend")
    st.write("How risk scores for pedestrians, cyclists and automobiles shift across years.")
 
    if not trend_wide.empty:
        user_cols = [c for c in trend_wide.columns if c in ["PEDESTRIAN", "BICYCLE", "AUTOMOBILE"]]
        line_colors = {
            "PEDESTRIAN": "#e63946",
            "BICYCLE":    "#f4a261",
            "AUTOMOBILE": "#4a6fa5"
        }
 
        if user_cols:
            fig2, ax2 = plt.subplots(figsize=(12, 4))
            for col in user_cols:
                ax2.plot(
                    trend_wide["year"], trend_wide[col],
                    marker="o", label=col.title(),
                    color=line_colors.get(col, "gray"),
                    linewidth=2, markersize=4
                )
            ax2.set_xlabel("Year")
            ax2.set_ylabel("Risk Score")
            ax2.set_title("Year-over-Year Risk Trend by Road User Type")
            ax2.legend()
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)
 
            ped_col  = next((c for c in user_cols if c == "PEDESTRIAN"), None)
            auto_col = next((c for c in user_cols if c == "AUTOMOBILE"), None)
 
            if ped_col and auto_col:
                trend_wide["vuln_gap"] = trend_wide[ped_col] - trend_wide[auto_col]
                worst_gap_yr = trend_wide.loc[trend_wide["vuln_gap"].idxmax()]
                st.write(
                    f"**Largest pedestrian vs automobile risk gap:** "
                    f"Year {int(worst_gap_yr['year'])} "
                    f"(gap = {worst_gap_yr['vuln_gap']:.4f})"
                )
 
            st.write("---")
 
            st.subheader("Worst and Best Years per User Type")
 
            col_wb1, col_wb2, col_wb3 = st.columns(3)
            with col_wb1:
                st.markdown("**Pedestrian**")
                st.write(worst_best_year(trend_df, "PEDESTRIAN"))
            with col_wb2:
                st.markdown("**Cyclist**")
                st.write(worst_best_year(trend_df, "BICYCLE"))
            with col_wb3:
                st.markdown("**Automobile**")
                st.write(worst_best_year(trend_df, "AUTOMOBILE"))
 
            st.subheader("Top 3 Worst Years for Pedestrians and Cyclists")
            top3_vuln = top_3_vulnerable_years(trend_df)
            if not top3_vuln.empty:
                st.dataframe(top3_vuln, use_container_width=True, hide_index=True)
            else:
                st.info("No data available.")
 
        else:
            st.warning("Could not find PEDESTRIAN / BICYCLE / AUTOMOBILE columns in trend data.")
            st.write("Columns found:", trend_wide.columns.tolist())
 
    else:
        st.info("No year-over-year trend data available.")
 
    with st.expander("Show full risk trend data table"):
        st.dataframe(trend_df, use_container_width=True, hide_index=True)