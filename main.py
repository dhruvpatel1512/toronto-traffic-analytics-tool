import sys
import os
import matplotlib.pyplot as plt
import pandas as pd

from src.data_loader import load_data
from src.hourly import collisions_by_hour, get_peak_hour
from src.neighbourhood import collisions_by_neighbourhood, top_10_neighbourhoods, plot_top_neighbourhoods, NEIGHBOURHOOD_COL
from src.severity_analysis import collision_severity, fatal_collisions
from src.road_user import collisions_by_road_user, vulnerable_road_users, vulnerable_user_summary

DATA_PATH = "data/Traffic_Collisions_Open_Data.csv"
OUTPUT_DIR  = "outputs"
  
def save_figure(fig: plt.Figure, filename: str) -> None:

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filepath = os.path.join(OUTPUT_DIR, filename)
    fig.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Chart saved: {filepath}")

def run_pipeline():
    print("Toronto Traffic Collision Analytics Tool")
    print("-" * 40)
 
    # US-01: Load and validate dataset
    print("\nLoading dataset...\n")
    df = load_data(DATA_PATH)
 
    if df is None:
        print(f"Error: Could not load data from {DATA_PATH}")
        sys.exit(1)
 
    print("\nDataset ready: {df.shape[0]} rows, {df.shape[1]} columns")
    print("\nPreview rows:\n",(df.head()))


    #US-02 - Collisions by Hour
    print("\nAnalyzing collisions by hour of day...")
    hourly_stats = collisions_by_hour(df)
    print("\nCollisions by Hour:")
    print(hourly_stats)
    peak_hour = get_peak_hour(df)
    if peak_hour is not None:
        time_of_day = hourly_stats.loc[hourly_stats['hour'] == peak_hour, 'time_of_day'].values[0]
        print(f"\nPeak hour for collisions: {peak_hour}:00 {time_of_day}")
    else:
        print("\nNo valid hour data available to determine peak hour.")

    #US-03 - Collisions by Neighbourhood
    print("\nAnalyzing collisions by neighbourhood...\n")
    neighbourhood_stats = collisions_by_neighbourhood(df)
    print(f"Total neighbourhoods found:", len(neighbourhood_stats))
    print("\nTop 10 Neighbourhoods by Collision Count:")
    print(top_10_neighbourhoods(df).to_string(index=False),"\n")
    
    save_figure(plot_top_neighbourhoods(df, top_n=10), "top_neighbourhoods.png")

    #US-04 - Collision Severity Analysis
    print("\nAnalyzing collision severity...\n")
    severity_stats = collision_severity(df)
    print("Collision Severity Breakdown:")
    print(severity_stats.to_string(index=False))

    fatals = fatal_collisions(df)
    print(f"\nTotal fatal collisions: {len(fatals)}")

    #US-05 - Collisions by Road User Type
    print("\nAnalyzing road user type breakdown...\n")
    
    user_stats = collisions_by_road_user(df)
    print("Road User Type Breakdown:")
    print(user_stats.to_string(index=False))

    vulnerable = vulnerable_road_users(df)
    print(f"\nVulnerable road user records (pedestrians + cyclists): {len(vulnerable)}")

    vulnerable_road_users_summary = vulnerable_user_summary(df)
    print("\nVulnerable Road User Summary:\n",vulnerable_road_users_summary.to_string(index=False))




if __name__ == "__main__":

    run_pipeline()
