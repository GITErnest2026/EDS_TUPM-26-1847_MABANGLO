import kagglehub
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plotly.express as px
import os
import shutil

def run_pipeline():
    # 1. SETUP FOLDERS (Including the missing ones!)
    os.makedirs('data', exist_ok=True)
    os.makedirs('outputs/static', exist_ok=True)
    os.makedirs('outputs/animations', exist_ok=True)
    os.makedirs('outputs/tables', exist_ok=True) # <-- Fixes missing folder

    # 2. LOAD DATA
    print("Downloading data...")
    path = kagglehub.dataset_download("ziya07/uav-autonomous-navigation-dataset")
    original_csv = os.path.join(path, 'uav_navigation_dataset.csv')
    
    # Save a copy of the original data to our data/ folder
    shutil.copy(original_csv, 'data/original_dataset.csv')
    
    df = pd.read_csv(original_csv)

    # 3. CLEAN & FILTER
    initial_rows = len(df)
    df = df.dropna(subset=['latitude', 'longitude', 'wind_speed', 'speed'])
    df = df[df['speed'] > 0].copy()
    final_rows = len(df)
    
    cleaning_summary = f"Initial Rows: {initial_rows}\nDropped Rows: {initial_rows - final_rows}\nFinal Rows: {final_rows}"
    
    # Save the cleaning summary to outputs/tables/
    with open('outputs/tables/cleaning_summary.txt', 'w') as f:
        f.write(cleaning_summary)

    # Save the cleaned data to data/ folder
    df.to_csv('data/cleaned_dataset.csv', index=False)
    
    data_preview = df[['timestamp', 'latitude', 'longitude', 'speed', 'wind_speed']].head(5).to_html(classes='table', index=False)

    # 4. CALCULATE DRIFT
    df['drift'] = np.sqrt(
        ((df['latitude'] - df['latitude'].iloc[0]) * 111320)**2 + 
        ((df['longitude'] - df['longitude'].iloc[0]) * 111320 * np.cos(np.radians(df['latitude'].iloc[0])))**2
    )

    stats = {
        "Mean Drift": round(np.mean(df['drift']), 2),
        "Median Drift": round(np.median(df['drift']), 2),
        "Variance": round(np.var(df['drift'], ddof=1), 2),
        "Std Dev": round(np.std(df['drift'], ddof=1), 2)
    }

    # Save the stats to outputs/tables/
    stats_df = pd.DataFrame([stats])
    stats_df.to_csv('outputs/tables/descriptive_stats.csv', index=False)

    # 5. GRAPHS & ANIMATIONS
    plt.figure()
    plt.scatter(df['longitude'], df['latitude'], c=df['drift'])
    plt.title('GPS Drift Path')
    plt.savefig('outputs/static/graph1.png')
    plt.close()

    plt.figure()
    plt.hist(df['drift'], bins=20)
    plt.title('Drift Distribution')
    plt.savefig('outputs/static/graph2.png')
    plt.close()

    df['wind_group'] = np.where(df['wind_speed'] > df['wind_speed'].median(), 'High Wind', 'Low Wind')
    df.boxplot(column='drift', by='wind_group')
    plt.suptitle('')
    plt.savefig('outputs/static/graph3.png')
    plt.close()

    df_anim = df.iloc[::50].reset_index()
    fig1 = px.scatter(df_anim, x='longitude', y='latitude', animation_frame='index', title='Flight Track')
    fig1.write_html('outputs/animations/anim1.html')
    fig2 = px.scatter(df_anim, x='wind_speed', y='drift', animation_frame='index', title='Drift vs Wind')
    fig2.write_html('outputs/animations/anim2.html')

    # 6. RETURN EVERYTHING TO FLASK
    return {
        "stats": stats,
        "cleaning_summary": cleaning_summary,
        "data_preview": data_preview
    }