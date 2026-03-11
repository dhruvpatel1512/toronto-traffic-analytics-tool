# Toronto Traffic Collision Analytics Tool

A modular Python analytics tool and Streamlit dashboard that loads, cleans, and analyses the Toronto Traffic Collisions dataset. Built using Agile Scrum practices across two one-week sprints, with Test-Driven Development (TDD) throughout.

---

## Project Overview

This tool helps analysts answer key questions about Toronto traffic collisions:

- When do collisions occur most frequently?
- Which neighbourhoods have the highest incident rates?
- Which road users face the greatest risk?
- How does collision severity vary by time and location?

---

## Project Structure

```
toronto-traffic-analytics/
├── data/
│   └── toronto_collisions.csv
├── src/
│   ├── data_loader.py        # Load and validate dataset
│   ├── data_cleaner.py       # Cleaning functions (refactored module)
│   ├── hourly.py             # Collisions by hour of day
│   ├── neighbourhood.py      # Collisions by neighbourhood
│   ├── severity.py           # Collision severity analysis
│   ├── road_users.py         # Road user type breakdown
│   ├── time_trends.py        # Day-of-week and monthly trends
│   ├── locations.py          # Top danger zones
│   └── risk_index.py         # Pedestrian and cyclist risk index
├── tests/
│   ├── test_data_loader.py
│   ├── test_hourly.py
│   ├── test_neighbourhood.py
│   └── test_severity.py
├── app.py                    # Streamlit dashboard
├── main.py                   # Pipeline entry point
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Installation

**1. Clone the repository**

```bash
git clone https://github.com/<your-team>/<your-repo>.git
cd toronto-traffic-analytics
```

**2. Create and activate a virtual environment**

```bash
python -m venv .venv
source .venv/bin/activate      # macOS / Linux
.venv\Scripts\activate         # Windows
```

**3. Install dependencies**

```bash
pip install -r requirements.txt
```

**4. Add the dataset**

Place `toronto_collisions.csv` inside the `data/` folder before running any analysis.

---

## Running Tests

Run the full test suite from the project root:

```bash
pytest
```

Run with coverage reporting:

```bash
pytest --cov=src --cov-report=term-missing
```

Target: 80% or higher line coverage across all `src/` modules.

---

## Running the Dashboard

Launch the Streamlit dashboard with:

```bash
streamlit run app.py
```

The dashboard will open in your browser automatically. It includes:

- KPI cards: total collisions, fatal count, peak hour
- Hourly collision bar chart
- Top 10 neighbourhoods by collision count
- Severity distribution chart
- Road user type breakdown
- Monthly collision trend line chart
- Interactive filters for date range or neighbourhood

---

## Running the Analytics Pipeline

To run the full analytics pipeline without the dashboard:

```bash
python main.py
```

---

## Development Practices

- One feature branch per user story, no direct commits to `main`
- All commit messages tagged with story IDs: `[US-XX]`
- TDD stories follow Red → Green → Refactor commit sequence
- All PRs require at least one teammate review before merging
- Taiga board updated live throughout each sprint

---

## Team Members
* Anudeep Teja
* Dhruv Patel
* Neelam Neelam
* Kemakolam Uzoh

· March–April 2026 · Agile Sprint Plan
