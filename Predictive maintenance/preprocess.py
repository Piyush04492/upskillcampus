import os
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def load_data(dataset_name, data_dir="data/Turbofan engine"):
    """
    Loads train, test, and ground-truth RUL files for a given dataset name (e.g., 'FD001').
    """
    train_path = os.path.join(data_dir, f"train_{dataset_name}.txt")
    test_path = os.path.join(data_dir, f"test_{dataset_name}.txt")
    rul_path = os.path.join(data_dir, f"RUL_{dataset_name}.txt")
    
    # Columns mapping:
    # 1. unit number
    # 2. time, in cycles
    # 3. operational setting 1
    # 4. operational setting 2
    # 5. operational setting 3
    # 6-26. sensor measurement 1 to 21
    columns = ['unit_nr', 'time_cycles', 'op_setting_1', 'op_setting_2', 'op_setting_3'] + [f'sensor_{i}' for i in range(1, 22)]
    
    train_df = pd.read_csv(train_path, sep=r'\s+', header=None, names=columns)
    test_df = pd.read_csv(test_path, sep=r'\s+', header=None, names=columns)
    rul_df = pd.read_csv(rul_path, sep=r'\s+', header=None, names=['RUL'])
    
    # Ground truth RUL has 1-indexed units corresponding to the order of lines
    rul_df['unit_nr'] = rul_df.index + 1
    
    return train_df, test_df, rul_df

def drop_constant_columns(train_df, test_df, threshold=1e-5):
    """
    Identifies and drops columns that have near-zero variance in the training set.
    """
    sensor_cols = [f'sensor_{i}' for i in range(1, 22)]
    variances = train_df[sensor_cols].var()
    non_constant_sensors = variances[variances > threshold].index.tolist()
    
    keep_cols = ['unit_nr', 'time_cycles', 'op_setting_1', 'op_setting_2', 'op_setting_3'] + non_constant_sensors
    return train_df[keep_cols], test_df[keep_cols], non_constant_sensors

def normalize_sensors(train_df, test_df, sensor_cols, num_conditions=1):
    """
    Normalizes sensors. For num_conditions > 1, clusters operational settings using KMeans
    and normalizes sensors within each cluster to remove environmental effects.
    """
    train_df = train_df.copy()
    test_df = test_df.copy()
    
    # Cast to float to avoid pandas dtype assignment errors
    train_df[sensor_cols] = train_df[sensor_cols].astype(float)
    test_df[sensor_cols] = test_df[sensor_cols].astype(float)
    
    setting_cols = ['op_setting_1', 'op_setting_2', 'op_setting_3']
    
    if num_conditions == 1:
        # Standard Scaling on all sensors globally
        scaler = StandardScaler()
        train_df[sensor_cols] = scaler.fit_transform(train_df[sensor_cols])
        test_df[sensor_cols] = scaler.transform(test_df[sensor_cols])
    else:
        # Cluster the operational settings into num_conditions clusters
        kmeans = KMeans(n_clusters=num_conditions, random_state=42, n_init=10)
        train_df['condition_cluster'] = kmeans.fit_predict(train_df[setting_cols])
        test_df['condition_cluster'] = kmeans.predict(test_df[setting_cols])
        
        # Fit a scaler per cluster and transform the sensors within each cluster
        scalers = {}
        for cluster in range(num_conditions):
            train_mask = train_df['condition_cluster'] == cluster
            test_mask = test_df['condition_cluster'] == cluster
            
            if train_mask.sum() > 0:
                scaler = StandardScaler()
                train_df.loc[train_mask, sensor_cols] = scaler.fit_transform(train_df.loc[train_mask, sensor_cols])
                
                if test_mask.sum() > 0:
                    test_df.loc[test_mask, sensor_cols] = scaler.transform(test_df.loc[test_mask, sensor_cols])
                scalers[cluster] = scaler
        
        train_df = train_df.drop(columns=['condition_cluster'])
        test_df = test_df.drop(columns=['condition_cluster'])
        
    return train_df, test_df

def compute_rolling_features(df, sensor_cols, window_size=15):
    """
    Computes rolling mean and standard deviation for sensor columns per unit.
    """
    df = df.copy()
    
    # Pre-allocate dictionaries for new columns to avoid fragmentation
    rolling_means = {}
    rolling_stds = {}
    
    for col in sensor_cols:
        # Group by unit_nr and compute rolling mean and std
        rolling = df.groupby('unit_nr')[col].rolling(window=window_size, min_periods=1)
        rolling_means[f'{col}_mean'] = rolling.mean().reset_index(level=0, drop=True)
        rolling_stds[f'{col}_std'] = rolling.std().reset_index(level=0, drop=True)
    
    # Convert to DataFrames and join
    df_means = pd.DataFrame(rolling_means, index=df.index)
    df_stds = pd.DataFrame(rolling_stds, index=df.index)
    
    # Fill standard deviation for the very first step (where rolling std is NaN) with 0
    df_stds = df_stds.fillna(0)
    
    return pd.concat([df, df_means, df_stds], axis=1)

def get_preprocessed_data(dataset_name, window_size=15, max_rul=125, use_piecewise=True, data_dir="data/Turbofan engine"):
    """
    Main preprocessing pipeline for a given dataset name (e.g. 'FD001').
    Returns:
        X_train, y_train: Training features and labels
        X_test, y_test: Test features and labels (evaluated at the last cycle of each unit)
    """
    # 1. Load data
    train_df, test_df, rul_df = load_data(dataset_name, data_dir)
    
    # 2. Determine number of operational conditions
    # FD001, FD003 have 1 condition. FD002, FD004 have 6 conditions.
    num_conditions = 6 if dataset_name in ['FD002', 'FD004'] else 1
    
    # 3. Drop constant columns
    train_df, test_df, active_sensors = drop_constant_columns(train_df, test_df)
    
    # 4. Normalize sensors (accounting for conditions if multiple exist)
    train_df, test_df = normalize_sensors(train_df, test_df, active_sensors, num_conditions)
    
    # 5. Compute targets for training
    # Training runs to failure, so for each unit, max_cycle is failure time.
    max_cycles = train_df.groupby('unit_nr')['time_cycles'].max().rename('max_cycle')
    train_df = train_df.merge(max_cycles, left_on='unit_nr', right_index=True)
    train_df['RUL'] = train_df['max_cycle'] - train_df['time_cycles']
    train_df = train_df.drop(columns=['max_cycle'])
    
    if use_piecewise:
        # Piecewise RUL models cap the maximum RUL since early cycles have normal wear
        train_df['RUL'] = np.minimum(train_df['RUL'], max_rul)
        
    # 6. Compute rolling features
    train_df = compute_rolling_features(train_df, active_sensors, window_size)
    test_df = compute_rolling_features(test_df, active_sensors, window_size)
    
    # 7. Define feature columns (raw settings, raw active sensors, and their rolling features)
    feature_cols = ['op_setting_1', 'op_setting_2', 'op_setting_3'] + active_sensors
    feature_cols += [f'{s}_mean' for s in active_sensors]
    feature_cols += [f'{s}_std' for s in active_sensors]
    
    # 8. Filter training data: drop the first window_size-1 cycles per unit
    # (since they don't have complete history for rolling window)
    train_filtered = train_df.groupby('unit_nr').apply(lambda x: x.iloc[window_size-1:]).reset_index(drop=True)
    
    X_train = train_filtered[feature_cols].values
    y_train = train_filtered['RUL'].values
    
    # 9. Extract the test features: only the last cycle for each test unit
    test_last = test_df.groupby('unit_nr').last().reset_index()
    
    # Align test targets with test units
    test_merged = test_last.merge(rul_df, on='unit_nr')
    
    X_test = test_merged[feature_cols].values
    y_test = test_merged['RUL'].values
    
    return X_train, y_train, X_test, y_test, feature_cols

if __name__ == "__main__":
    # Quick sanity check
    for ds in ['FD001', 'FD002', 'FD003', 'FD004']:
        X_train, y_train, X_test, y_test, cols = get_preprocessed_data(ds, window_size=15)
        print(f"Dataset {ds}:")
        print(f"  X_train shape: {X_train.shape}, y_train shape: {y_train.shape}")
        print(f"  X_test shape: {X_test.shape}, y_test shape: {y_test.shape}")
        print(f"  Number of features: {len(cols)}")
