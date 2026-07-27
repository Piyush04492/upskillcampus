import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import holidays

# Configure styling
sns.set_theme(style="whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)
plt.rcParams['font.size'] = 12

# File paths
train_path = r"c:\Users\piyus\OneDrive\Desktop\ML\LR\Forecasting of Smart city traffic patterns\train_aWnotuB.csv"
output_dir = r"C:\Users\piyus\.gemini\antigravity\brain\0b04f825-8de5-4a91-9576-9d6cd299937e"

print("Loading data...")
df = pd.read_csv(train_path)
df['DateTime'] = pd.to_datetime(df['DateTime'])

# Extract time-based features
df['Hour'] = df['DateTime'].dt.hour
df['DayOfWeek'] = df['DateTime'].dt.dayofweek
df['Day'] = df['DateTime'].dt.day
df['Month'] = df['DateTime'].dt.month
df['Year'] = df['DateTime'].dt.year
df['IsWeekend'] = df['DayOfWeek'].apply(lambda x: 1 if x >= 5 else 0)

# Load holidays for India and US
years = df['Year'].unique().tolist()
# Add 2017 in case
if 2017 not in years:
    years.append(2017)
    
in_holidays = holidays.India(years=years)
us_holidays = holidays.UnitedStates(years=years)

# Create a joint set of holiday dates
all_holiday_dates = set()
for date_val in list(in_holidays.keys()) + list(us_holidays.keys()):
    all_holiday_dates.add(date_val)

df['Date'] = df['DateTime'].dt.date
df['IsHoliday'] = df['Date'].apply(lambda x: 1 if x in all_holiday_dates else 0)

print(f"Total rows: {len(df)}")
print(f"Holiday rows: {df['IsHoliday'].sum()} ({df['IsHoliday'].mean() * 100:.2f}%)")

# 1. Hourly Traffic Profile plot
print("Generating hourly traffic profile plot...")
plt.figure(figsize=(12, 6))
sns.lineplot(data=df, x='Hour', y='Vehicles', hue='Junction', marker='o', palette='Set1', errorbar=None)
plt.title('Average Hourly Traffic Profile by Junction')
plt.xlabel('Hour of Day')
plt.ylabel('Average Vehicle Count')
plt.xticks(range(0, 24))
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'hourly_traffic_profile.png'), dpi=150)
plt.close()

# 2. Weekly Traffic Profile plot
print("Generating weekly traffic profile plot...")
plt.figure(figsize=(12, 6))
sns.lineplot(data=df, x='DayOfWeek', y='Vehicles', hue='Junction', marker='o', palette='Set1', errorbar=None)
plt.title('Average Daily Traffic Profile by Junction (0=Monday, 6=Sunday)')
plt.xlabel('Day of Week')
plt.ylabel('Average Vehicle Count')
plt.xticks(range(0, 7), ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'weekly_traffic_profile.png'), dpi=150)
plt.close()

# 3. Holiday vs Weekend vs Weekday plot
print("Generating holiday vs. weekend vs. weekday traffic comparison...")
# Define a category column
def categorize_day(row):
    if row['IsHoliday'] == 1:
        return 'Holiday'
    elif row['IsWeekend'] == 1:
        return 'Weekend'
    else:
        return 'Weekday'

df['DayType'] = df.apply(categorize_day, axis=1)

plt.figure(figsize=(12, 6))
sns.barplot(data=df, x='Junction', y='Vehicles', hue='DayType', palette='muted', errorbar=None)
plt.title('Average Traffic Count by Junction and Day Type')
plt.xlabel('Junction')
plt.ylabel('Average Vehicle Count')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'holiday_impact.png'), dpi=150)
plt.close()

# 4. Long-term Growth Trend
print("Generating long-term growth trend plot...")
# Group by Month-Year
df['YearMonth'] = df['DateTime'].dt.to_period('M')
trend_df = df.groupby(['Junction', 'YearMonth'])['Vehicles'].mean().reset_index()
trend_df['YearMonth_str'] = trend_df['YearMonth'].astype(str)

plt.figure(figsize=(14, 6))
sns.lineplot(data=trend_df, x='YearMonth_str', y='Vehicles', hue='Junction', marker='o', palette='Set1', sort=False)
plt.title('Monthly Average Traffic Trend (Growth Over Time)')
plt.xlabel('Month-Year')
plt.ylabel('Average Vehicle Count')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'yearly_trend.png'), dpi=150)
plt.close()

print("EDA analysis completed successfully. All plots saved to the artifacts directory.")
