# EDS_TUPM-26-1847_MABANGLO

**Topic ID:** AUT-03 GPS Drift Anomalies

## Dataset Source

- **URL:** <https://www.kaggle.com/datasets/ziya07/uav-autonomous-navigation-dataset>
- **Provider:** Kaggle (ziya07)
- **Unique Filter:** Rows where Speed > 0 (Active navigation only).
- **Variables:** Latitude, Longitude, Wind Speed, Speed, Timestamp.

## Setup Instructions

1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`
3. Run the application: `python app.py`
4. Open `http://127.0.0.1:5000` in your browser.
5. Register a new account to access the protected Research Dashboard.

## Features Retained from Lab 10

- Flask structure, user model, validated forms, and authentication.
- Shared `base.html` layout.
- Protected routes.

## New Features Added

- Animated Sign In, Sign Up, and Sign Out pages.
- Automated data pipeline (`analysis/pipeline.py`) using NumPy.
- 3 Static graphs and 2 Plotly animations inside the dashboard.
- About page detailing methodology.

### "Hi Sir, thank you for this semester!"
