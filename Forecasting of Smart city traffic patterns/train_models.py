import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
import holidays

# Output folder for plots
output_dir = r"C:\Users\piyus\.gemini\antigravity\brain\0b04f825-8de5-4a91-9576-9d6cd299937e"

# Load datasets
train_path = r"c:\Users\piyus\OneDrive\Desktop\ML\LR\Forecasting of Smart city traffic patterns\train_aWnotuB.csv"
test_path = r"c:\Users\piyus\OneDrive\Desktop\ML\LR\Forecasting of Smart city traffic patterns\datasets_8494_11879_test_BdBKkAj.csv"

df_train = pd.read_csv(train_path)
df_test = pd.read_csv(test_path)

df_train['DateTime'] = pd.to_datetime(df_train['DateTime'])
df_test['DateTime'] = pd.to_datetime(df_test['DateTime'])

# Combine train and test for uniform feature engineering
df_train['is_test'] = 0
df_test['is_test'] = 1
df_test['Vehicles'] = np.nan

df_all = pd.concat([df_train, df_test], ignore_index=True)

# 1. Feature Engineering
print("Engineering features...")
df_all['Hour'] = df_all['DateTime'].dt.hour
df_all['DayOfWeek'] = df_all['DateTime'].dt.dayofweek
df_all['Day'] = df_all['DateTime'].dt.day
df_all['Month'] = df_all['DateTime'].dt.month
df_all['Year'] = df_all['DateTime'].dt.year
df_all['IsWeekend'] = df_all['DayOfWeek'].apply(lambda x: 1 if x >= 5 else 0)

# Holiday feature
years = df_all['Year'].unique().tolist()
in_holidays = holidays.India(years=years)
us_holidays = holidays.UnitedStates(years=years)
all_holiday_dates = set(list(in_holidays.keys()) + list(us_holidays.keys()))

df_all['Date'] = df_all['DateTime'].dt.date
df_all['IsHoliday'] = df_all['Date'].apply(lambda x: 1 if x in all_holiday_dates else 0)

# TimeIndex: continuous hours elapsed since global start
min_datetime = df_all['DateTime'].min()
df_all['TimeIndex'] = (df_all['DateTime'] - min_datetime).dt.total_seconds() / 3600.0

# Split back to train and test
train_feats = df_all[df_all['is_test'] == 0].copy()
test_feats = df_all[df_all['is_test'] == 1].copy()

# 2. Time-Based Validation Split (last 2 months of training data: May and June 2017)
val_start_date = pd.to_datetime('2017-05-01 00:00:00')
train_split = train_feats[train_feats['DateTime'] < val_start_date].copy()
val_split = train_feats[train_feats['DateTime'] >= val_start_date].copy()

print(f"Train split shape: {train_split.shape}")
print(f"Validation split shape: {val_split.shape}")

# Columns to use for modeling
# For Linear Regression, we want one-hot encoded features
# For Random Forest, we can use numerical/categorical features

def prepare_features_for_lr(data, fit_dummies=None):
    # One-hot encode Hour, DayOfWeek, Month
    df_dummies = pd.get_dummies(data, columns=['Hour', 'DayOfWeek', 'Month'], drop_first=True)
    if fit_dummies is not None:
        # Align columns to what was seen in fit
        missing_cols = set(fit_dummies) - set(df_dummies.columns)
        for col in missing_cols:
            df_dummies[col] = 0
        df_dummies = df_dummies[fit_dummies]
    return df_dummies

# We will model each Junction separately because traffic volumes and growth trends differ drastically.
results = {}
val_predictions = []
test_predictions = []

for junction in sorted(train_feats['Junction'].unique()):
    print(f"\n--- Modeling Junction {junction} ---")
    
    # Filter datasets for this junction
    tr_j = train_split[train_split['Junction'] == junction].copy()
    val_j = val_split[val_split['Junction'] == junction].copy()
    test_j = test_feats[test_feats['Junction'] == junction].copy()
    
    # Skip if validation is empty (e.g. if we had no validation data for a junction)
    if len(val_j) == 0:
        continue
        
    print(f"Junction {junction} train samples: {len(tr_j)}, val samples: {len(val_j)}")
    
    # 2.1 Baseline Model: Historical Hour-of-Week Average
    # Predict average traffic for (Hour, DayOfWeek)
    baseline_lookup = tr_j.groupby(['Hour', 'DayOfWeek'])['Vehicles'].mean().reset_index()
    baseline_lookup.rename(columns={'Vehicles': 'Pred_Baseline'}, inplace=True)
    
    val_j_baseline = pd.merge(val_j, baseline_lookup, on=['Hour', 'DayOfWeek'], how='left')
    # Fill any NaNs with general train mean
    val_j_baseline['Pred_Baseline'] = val_j_baseline['Pred_Baseline'].fillna(tr_j['Vehicles'].mean())
    
    mae_base = mean_absolute_error(val_j['Vehicles'], val_j_baseline['Pred_Baseline'])
    rmse_base = root_mean_squared_error(val_j['Vehicles'], val_j_baseline['Pred_Baseline'])
    print(f"Baseline (Hour-of-Week Mean) -> MAE: {mae_base:.3f}, RMSE: {rmse_base:.3f}")
    
    # 2.2 Linear Regression Model
    # Features: TimeIndex, IsWeekend, IsHoliday + Hour/DayOfWeek/Month dummies
    features_lr = ['TimeIndex', 'IsWeekend', 'IsHoliday']
    
    tr_j_lr_all = prepare_features_for_lr(tr_j)
    lr_cols = features_lr + [col for col in tr_j_lr_all.columns if col.startswith(('Hour_', 'DayOfWeek_', 'Month_'))]
    
    X_train_lr = tr_j_lr_all[lr_cols].astype(float)
    y_train = tr_j['Vehicles'].values
    
    val_j_lr_all = prepare_features_for_lr(val_j, fit_dummies=lr_cols)
    X_val_lr = val_j_lr_all[lr_cols].astype(float)
    y_val = val_j['Vehicles'].values
    
    model_lr = Ridge(alpha=1.0)
    model_lr.fit(X_train_lr, y_train)
    
    pred_val_lr = model_lr.predict(X_val_lr)
    # Clip negative predictions to 0
    pred_val_lr = np.clip(pred_val_lr, 0, None)
    
    mae_lr = mean_absolute_error(y_val, pred_val_lr)
    rmse_lr = root_mean_squared_error(y_val, pred_val_lr)
    print(f"Ridge Linear Regression      -> MAE: {mae_lr:.3f}, RMSE: {rmse_lr:.3f}")
    
    # 2.3 Random Forest Regressor
    # Features: TimeIndex, Hour, DayOfWeek, Month, IsWeekend, IsHoliday
    features_rf = ['TimeIndex', 'Hour', 'DayOfWeek', 'Month', 'IsWeekend', 'IsHoliday']
    X_train_rf = tr_j[features_rf].astype(float)
    X_val_rf = val_j[features_rf].astype(float)
    
    model_rf = RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1)
    model_rf.fit(X_train_rf, y_train)
    
    pred_val_rf = model_rf.predict(X_val_rf)
    pred_val_rf = np.clip(pred_val_rf, 0, None)
    
    mae_rf = mean_absolute_error(y_val, pred_val_rf)
    rmse_rf = root_mean_squared_error(y_val, pred_val_rf)
    print(f"Random Forest Regressor      -> MAE: {mae_rf:.3f}, RMSE: {rmse_rf:.3f}")
    
    # 3. Model Comparison & Selection
    best_model_name = "Baseline"
    best_val_preds = val_j_baseline['Pred_Baseline'].values
    best_mae = mae_base
    
    if mae_lr < best_mae:
        best_model_name = "Linear Regression"
        best_val_preds = pred_val_lr
        best_mae = mae_lr
        
    if mae_rf < best_mae:
        best_model_name = "Random Forest"
        best_val_preds = pred_val_rf
        best_mae = mae_rf
        
    print(f"--> Selected Model for Junction {junction}: {best_model_name}")
    
    results[junction] = {
        'model_name': best_model_name,
        'val_mae': best_mae,
        'val_rmse': rmse_rf if best_model_name == "Random Forest" else (rmse_lr if best_model_name == "Linear Regression" else rmse_base)
    }
    
    # Save validation predictions for plotting
    val_j['Pred_Vehicles'] = best_val_preds
    val_predictions.append(val_j)
    
    # 4. Final Training and Test Set Forecasting
    # Train the selected best model on the ENTIRE training dataset (train + validation)
    print(f"Refitting {best_model_name} on entire train dataset for Junction {junction}...")
    full_train_j = train_feats[train_feats['Junction'] == junction].copy()
    y_full_train = full_train_j['Vehicles'].values
    
    if best_model_name == "Baseline":
        full_baseline_lookup = full_train_j.groupby(['Hour', 'DayOfWeek'])['Vehicles'].mean().reset_index()
        full_baseline_lookup.rename(columns={'Vehicles': 'Pred_Vehicles'}, inplace=True)
        test_j_pred = pd.merge(test_j, full_baseline_lookup, on=['Hour', 'DayOfWeek'], how='left')
        test_j_pred['Pred_Vehicles'] = test_j_pred['Pred_Vehicles'].fillna(full_train_j['Vehicles'].mean())
        test_pred_vals = test_j_pred['Pred_Vehicles'].values
        
    elif best_model_name == "Linear Regression":
        full_tr_lr = prepare_features_for_lr(full_train_j)
        full_lr_cols = features_lr + [col for col in full_tr_lr.columns if col.startswith(('Hour_', 'DayOfWeek_', 'Month_'))]
        
        X_full_lr = full_tr_lr[full_lr_cols].astype(float)
        test_j_lr_all = prepare_features_for_lr(test_j, fit_dummies=full_lr_cols)
        X_test_lr = test_j_lr_all[full_lr_cols].astype(float)
        
        full_model_lr = Ridge(alpha=1.0)
        full_model_lr.fit(X_full_lr, y_full_train)
        test_pred_vals = full_model_lr.predict(X_test_lr)
        test_pred_vals = np.clip(test_pred_vals, 0, None)
        
    elif best_model_name == "Random Forest":
        X_full_rf = full_train_j[features_rf].astype(float)
        X_test_rf = test_j[features_rf].astype(float)
        
        full_model_rf = RandomForestRegressor(n_estimators=100, max_depth=12, random_state=42, n_jobs=-1)
        full_model_rf.fit(X_full_rf, y_full_train)
        test_pred_vals = full_model_rf.predict(X_test_rf)
        test_pred_vals = np.clip(test_pred_vals, 0, None)
        
    test_j['Vehicles'] = test_pred_vals
    test_predictions.append(test_j)

# Combine validation predictions and create a plot
print("\n--- Generating validation performance plot ---")
df_val_preds = pd.concat(val_predictions, ignore_index=True)

# Select a week in June 2017 to show predictions vs actuals clearly
june_week_start = pd.to_datetime('2017-06-12 00:00:00')
june_week_end = pd.to_datetime('2017-06-19 00:00:00')
df_week = df_val_preds[(df_val_preds['DateTime'] >= june_week_start) & (df_val_preds['DateTime'] < june_week_end)]

plt.figure(figsize=(15, 10))
for i, junction in enumerate(sorted(df_val_preds['Junction'].unique()), 1):
    plt.subplot(2, 2, i)
    j_week = df_week[df_week['Junction'] == junction]
    if not j_week.empty:
        plt.plot(j_week['DateTime'], j_week['Vehicles'], label='Actual', alpha=0.7)
        plt.plot(j_week['DateTime'], j_week['Pred_Vehicles'], label='Predicted', alpha=0.7, linestyle='--')
        plt.title(f'Junction {junction} (Model: {results[junction]["model_name"]})')
        plt.xlabel('Date')
        plt.ylabel('Vehicles')
        plt.legend()
        plt.xticks(rotation=30)
plt.suptitle('Validation Performance: Actual vs Predicted (June 12-18, 2017)')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'validation_actual_vs_predicted.png'), dpi=150)
plt.close()

# Combine test predictions and save submissions.csv
print("\nSaving test forecasting results...")
df_test_preds = pd.concat(test_predictions, ignore_index=True)

# Verify the test output structure
submissions = df_test_preds[['ID', 'Vehicles']].copy()
# Round vehicles to integer since we are predicting traffic counts
submissions['Vehicles'] = submissions['Vehicles'].round().astype(int)

# Check and sort by ID if needed (or keep original test order)
# Let's read the test file again to make sure our submission file order matches exactly
df_original_test = pd.read_csv(test_path)
submissions = pd.merge(df_original_test[['ID']], submissions, on='ID', how='left')

submission_output_path = r"c:\Users\piyus\OneDrive\Desktop\ML\LR\Forecasting of Smart city traffic patterns\submissions.csv"
submissions.to_csv(submission_output_path, index=False)
print(f"Submissions saved successfully to {submission_output_path}")
print("Submissions shape:", submissions.shape)
print("Submissions nulls:", submissions.isnull().sum().to_dict())
print("Submissions preview:\n", submissions.head())

# Plot the forecasted values on the test set for a week in July 2017
print("Generating forecasting plot...")
july_week_start = pd.to_datetime('2017-07-10 00:00:00')
july_week_end = pd.to_datetime('2017-07-17 00:00:00')
df_test_week = df_test_preds[(df_test_preds['DateTime'] >= july_week_start) & (df_test_preds['DateTime'] < july_week_end)]

plt.figure(figsize=(15, 10))
for i, junction in enumerate(sorted(df_test_preds['Junction'].unique()), 1):
    plt.subplot(2, 2, i)
    j_test_week = df_test_week[df_test_week['Junction'] == junction]
    if not j_test_week.empty:
        plt.plot(j_test_week['DateTime'], j_test_week['Vehicles'], label='Forecast', color='green')
        plt.title(f'Junction {junction} (Model: {results[junction]["model_name"]})')
        plt.xlabel('Date')
        plt.ylabel('Vehicles')
        plt.legend()
        plt.xticks(rotation=30)
plt.suptitle('Test Set Forecast: Predicted Traffic (July 10-16, 2017)')
plt.tight_layout()
plt.savefig(os.path.join(output_dir, 'test_forecast_preview.png'), dpi=150)
plt.close()

# Print final validation metrics
print("\n--- Final Model Validation Metrics ---")
for junction, res in results.items():
    print(f"Junction {junction}: Best Model = {res['model_name']} | MAE = {res['val_mae']:.3f} | RMSE = {res['val_rmse']:.3f}")
