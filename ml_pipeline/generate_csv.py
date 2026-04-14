import os
import pandas as pd
import numpy as np
from sklearn.datasets import load_breast_cancer

def generate_enterprise_dataset():
    data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    os.makedirs(data_dir, exist_ok=True)
    
    # Load foundational dataset (569 rows)
    data = load_breast_cancer()
    base_df = pd.DataFrame(data.data, columns=data.feature_names)
    base_df['diagnosis'] = data.target
    
    # Map target: 0->M (malignant), 1->B (benign)
    base_df['diagnosis'] = base_df['diagnosis'].map({0: 'M', 1: 'B'})
    
    # Subset to our 5 required features
    cols_to_keep = ['diagnosis', 'mean radius', 'mean texture', 'mean perimeter', 'mean area', 'mean smoothness']
    base_df = base_df[cols_to_keep].copy()
    
    # Rename for our app
    base_df = base_df.rename(columns={
        'mean radius': 'radius_mean',
        'mean texture': 'texture_mean',
        'mean perimeter': 'perimeter_mean',
        'mean area': 'area_mean',
        'mean smoothness': 'smoothness_mean'
    })
    
    print("Base dataset loaded (569 rows). Starting synthetic Gaussian augmentation...")
    
    # We want ~20,000 rows
    target_rows = 20000
    repeats = (target_rows // len(base_df)) + 1
    
    # Duplicate base dataset
    augmented_dfs = [base_df.copy()]
    
    np.random.seed(42)
    features = ['radius_mean', 'texture_mean', 'perimeter_mean', 'area_mean', 'smoothness_mean']
    
    for i in range(1, repeats):
        noise_df = base_df.copy()
        
        # Apply strict Gaussian noise to numerical features (e.g., +/- 1-3%)
        for feature in features:
            std_dev = noise_df[feature].std()
            # We add very small constrained noise so we don't break the logical boundaries of Malignant/Benign
            noise = np.random.normal(0, std_dev * 0.05, size=len(noise_df))
            noise_df[feature] = noise_df[feature] + noise
            # Ensure no negatives
            noise_df[feature] = np.maximum(noise_df[feature], 0.001)
            
        augmented_dfs.append(noise_df)
    
    final_df = pd.concat(augmented_dfs, ignore_index=True)
    final_df = final_df.sample(frac=1, random_state=42).reset_index(drop=True)
    
    # Trim exactly to 20,000
    final_df = final_df.iloc[:20000]
    
    # Add IDs
    final_df['id'] = range(1000000, 1000000 + len(final_df))
    
    # Reorder
    cols_order = ['id', 'diagnosis', 'radius_mean', 'texture_mean', 'perimeter_mean', 'area_mean', 'smoothness_mean']
    final_df = final_df[cols_order]
    
    csv_path = os.path.join(data_dir, 'breast_cancer.csv')
    final_df.to_csv(csv_path, index=False)
    
    print(f"Enterprise Dataset Built: {len(final_df)} rows globally distributed.")
    print(f"Path: {csv_path}")

if __name__ == "__main__":
    generate_enterprise_dataset()
