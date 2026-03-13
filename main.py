
import sys
from src.data_loader import load_data
from src.hourly import collisions_by_hour, get_peak_hour

DATA_PATH = "data/Traffic_Collisions_Open_Data.csv"

def run_pipeline():

    print("Toronto Traffic Collision Analytics Tool\n")

    print("Loading dataset...\n")

    df = load_data(DATA_PATH)


    if df is None:
        print(f"Error: Could not load data from {DATA_PATH}")
        sys.exit(1)

    #print("\nDataset loaded:", df.shape[0], "rows,", df.shape[1], "columns")
    print("\n",df)

    #US-02 - Collisions by Hour
    print("\nAnalyzing collisions by hour of day...")
    hourly_stats = collisions_by_hour(df)
    print("\nCollisions by Hour:")
    print(hourly_stats)
    peak_hour = get_peak_hour(df)
    if peak_hour is not None:
        print(f"\nPeak hour for collisions: {peak_hour}:00")
    else:
        print("\nNo valid hour data available to determine peak hour.")
      

if __name__ == "__main__":

    run_pipeline()
