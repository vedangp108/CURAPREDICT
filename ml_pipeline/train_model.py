import os
import joblib
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, StratifiedKFold
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import shap

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except ImportError:
    HAS_XGB = False
    print("Warning: xgboost not installed. Skipping XGBoost comparison.")

def main():
    print("Loading augmented Enterprise Dataset via Pandas...")
    
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    csv_path = os.path.join(data_dir, 'breast_cancer.csv')
    
    if not os.path.exists(csv_path):
        print(f"Error: Could not find custom dataset at {csv_path}")
        return

    df = pd.read_csv(csv_path)

    # Decode diagnosis
    # Malignant (0), Benign (1)
    df['diagnosis'] = df['diagnosis'].map({'M': 0, 'B': 1})
    
    features = ['radius_mean', 'texture_mean', 'perimeter_mean', 'area_mean', 'smoothness_mean']
    X = df[features].values
    y = df['diagnosis'].values
    
    # Extract train and test set
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Standardizing mathematical spaces...")
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    print("Training Isolation Forest for Medical Outlier Detection (Safety Layer)...")
    iso_forest = IsolationForest(contamination=0.05, random_state=42)
    iso_forest.fit(X_train_scaled) # Fits purely on normal distribution logic
    
    print("Comparing Architectures (Random Forest vs Logistic vs XGBoost)...")
    
    models_to_test = {
        "RandomForest": RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
        "LogisticRegression": LogisticRegression(max_iter=1000, class_weight='balanced')
    }
    if HAS_XGB:
        models_to_test["XGBoost"] = XGBClassifier(eval_metric='logloss', random_state=42)
        
    best_f1 = 0
    best_model_name = ""
    best_model = None
    best_raw_estimator = None

    for name, raw_clf in models_to_test.items():
        print(f"--> Evaluating {name}...")
        calibrated_clf = CalibratedClassifierCV(estimator=raw_clf, method='sigmoid', cv=5)
        calibrated_clf.fit(X_train_scaled, y_train)
        
        y_pred = calibrated_clf.predict(X_test_scaled)
        f1 = f1_score(y_test, y_pred)
        
        print(f"    Recall: {recall_score(y_test, y_pred):.4f} | F1: {f1:.4f}")
        
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model = calibrated_clf
            best_raw_estimator = raw_clf

    print(f"\nWinning Architecture Selected: {best_model_name} (F1: {best_f1:.4f})")
    
    # We must train the raw estimator once on the full training set to generate the SHAP explainer
    best_raw_estimator.fit(X_train_scaled, y_train)
    
    print("Calculating Exact SHAP Explainer...")
    if best_model_name == "LogisticRegression":
        explainer = shap.LinearExplainer(best_raw_estimator, X_train_scaled)
    else:
        explainer = shap.TreeExplainer(best_raw_estimator)
    
    print("\n--- Final Model Validation Meta-Stats ---")
    y_pred = best_model.predict(X_test_scaled)
    print(f"Accuracy:  {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall:    {recall_score(y_test, y_pred):.4f}")
    print(f"F1-Score:  {f1_score(y_test, y_pred):.4f}")
    print("\nConfusion Matrix:")
    print(confusion_matrix(y_test, y_pred))
    
    # Save the architecture
    output_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'backend', 'ml_models')
    os.makedirs(output_dir, exist_ok=True)
    
    model_path = os.path.join(output_dir, 'model.pkl')
    scaler_path = os.path.join(output_dir, 'scaler.pkl')
    explainer_path = os.path.join(output_dir, 'explainer.pkl') # SHAP wrapper
    outlier_path = os.path.join(output_dir, 'iso_forest.pkl') # Isolation Forest safety layer
    
    joblib.dump(best_model, model_path)
    joblib.dump(scaler, scaler_path)
    joblib.dump(explainer, explainer_path)
    joblib.dump(iso_forest, outlier_path)
    
    print("\nEnterprise ML Architectures correctly assembled.")
    print(f"Saved to: {output_dir}")

if __name__ == "__main__":
    main()
