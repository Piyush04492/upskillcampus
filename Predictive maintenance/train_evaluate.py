import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.linear_model import Ridge
from sklearn.ensemble import RandomForestRegressor
from xgboost import XGBRegressor
from sklearn.metrics import root_mean_squared_error

from preprocess import get_preprocessed_data

# Artifact directory to save plots
ARTIFACT_DIR = r"C:\Users\piyus\.gemini\antigravity\brain\06b9599f-cf00-4eb4-9e3e-6acc08a94af5"

def compute_s_score(y_true, y_pred):
    """
    Computes the CMAPSS asymmetric S-score:
    d = y_pred - y_true
    For d < 0 (underestimation): s = exp(-d/13) - 1
    For d >= 0 (overestimation): s = exp(d/10) - 1
    """
    d = y_pred - y_true
    s = np.zeros_like(d)
    
    under_mask = d < 0
    s[under_mask] = np.exp(-d[under_mask] / 13.0) - 1.0
    s[~under_mask] = np.exp(d[~under_mask] / 10.0) - 1.0
    
    return np.sum(s)

def run_experiment():
    datasets = ['FD001', 'FD002', 'FD003', 'FD004']
    models = {
        'Ridge': Ridge(alpha=1.0),
        'RandomForest': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        'XGBoost': XGBRegressor(n_estimators=100, max_depth=5, learning_rate=0.05, random_state=42, n_jobs=-1)
    }
    
    results = []
    
    # Store predictions for plotting
    plot_data = {}
    
    for ds in datasets:
        print(f"\n==================== Processing {ds} ====================")
        
        # Test both target strategies: Piecewise vs Linear RUL
        for piecewise in [True, False]:
            label_strategy = "Piecewise" if piecewise else "Linear"
            print(f"\n--- Strategy: {label_strategy} RUL ---")
            
            # Load and preprocess
            X_train, y_train, X_test, y_test, features = get_preprocessed_data(
                ds, window_size=15, max_rul=125, use_piecewise=piecewise
            )
            
            for model_name, model in models.items():
                # Fit model
                model.fit(X_train, y_train)
                
                # Predict
                y_pred_train = model.predict(X_train)
                y_pred_test = model.predict(X_test)
                
                # Clip predictions below 0 to 0 (RUL cannot be negative)
                y_pred_test = np.clip(y_pred_test, 0, None)
                
                # Evaluate
                rmse = root_mean_squared_error(y_test, y_pred_test)
                s_score = compute_s_score(y_test, y_pred_test)
                
                print(f"[{model_name}] Test RMSE: {rmse:.2f} | S-score: {s_score:.1f}")
                
                results.append({
                    'Dataset': ds,
                    'Label_Strategy': label_strategy,
                    'Model': model_name,
                    'RMSE': rmse,
                    'S-score': s_score
                })
                
                # Store XGBoost Piecewise predictions for plotting
                if model_name == 'XGBoost' and piecewise:
                    plot_data[ds] = {
                        'y_test': y_test,
                        'y_pred': y_pred_test
                    }
                    
    # Save results to a DataFrame
    df_results = pd.DataFrame(results)
    df_results.to_csv("evaluation_results.csv", index=False)
    print("\nResults saved to 'evaluation_results.csv'")
    
    # Create prediction comparison plots and save to artifacts
    create_plots(plot_data)
    
    # Print formatted markdown table
    print("\nSummary Table:")
    cols = df_results.columns.tolist()
    print("| " + " | ".join(cols) + " |")
    print("| " + " | ".join(["---"] * len(cols)) + " |")
    for _, row in df_results.iterrows():
        row_vals = []
        for c in cols:
            val = row[c]
            if isinstance(val, float):
                if c == 'S-score':
                    row_vals.append(f"{val:.1f}")
                else:
                    row_vals.append(f"{val:.2f}")
            else:
                row_vals.append(str(val))
        print("| " + " | ".join(row_vals) + " |")

def create_plots(plot_data):
    """
    Creates a comparison plot of true vs predicted RUL for the test set engines
    and saves the images in the artifact directory.
    """
    os.makedirs(ARTIFACT_DIR, exist_ok=True)
    
    # Set plot style for premium aesthetic
    plt.rcParams['figure.facecolor'] = '#121212'
    plt.rcParams['axes.facecolor'] = '#1e1e1e'
    plt.rcParams['text.color'] = '#ffffff'
    plt.rcParams['axes.labelcolor'] = '#ffffff'
    plt.rcParams['xtick.color'] = '#ffffff'
    plt.rcParams['ytick.color'] = '#ffffff'
    plt.rcParams['grid.color'] = '#333333'
    
    for ds, data in plot_data.items():
        y_test = data['y_test']
        y_pred = data['y_pred']
        
        # Sort by actual RUL to make the plot clean and readable
        sorted_indices = np.argsort(y_test)
        y_test_sorted = y_test[sorted_indices]
        y_pred_sorted = y_pred[sorted_indices]
        
        plt.figure(figsize=(10, 5))
        plt.plot(y_test_sorted, label='True RUL', color='#4CAF50', linewidth=2.5)
        plt.scatter(range(len(y_pred_sorted)), y_pred_sorted, label='Predicted RUL (XGBoost)', color='#FF9800', alpha=0.7, s=25)
        
        plt.title(f'{ds} Test Set RUL Predictions (Sorted by True RUL)', fontsize=14, pad=15)
        plt.xlabel('Engine Unit Index (Sorted)', fontsize=12)
        plt.ylabel('Remaining Useful Life (RUL) in Cycles', fontsize=12)
        plt.grid(True, linestyle='--', alpha=0.5)
        plt.legend(facecolor='#1e1e1e', edgecolor='#333333')
        plt.tight_layout()
        
        plot_path = os.path.join(ARTIFACT_DIR, f'rul_predictions_{ds}.png')
        plt.savefig(plot_path, dpi=150, facecolor=plt.gcf().get_facecolor(), edgecolor='none')
        plt.close()
        print(f"Saved plot for {ds} to {plot_path}")

if __name__ == "__main__":
    run_experiment()
