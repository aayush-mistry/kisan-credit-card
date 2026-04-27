import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os

def train_model():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, 'farmer_data.csv')
    
    if not os.path.exists(data_path):
        print("Data not found. Generating data...")
        from generate_data import generate_synthetic_data
        df = generate_synthetic_data()
        df.to_csv(data_path, index=False)
    else:
        df = pd.read_csv(data_path)
        
    print(f"Loaded {len(df)} records.")
    
    # Feature Engineering
    # Encode categorical variable
    le = LabelEncoder()
    df['crop_type_encoded'] = le.fit_transform(df['crop_type'])
    
    # Features and target
    X = df[['crop_type_encoded', 'rainfall', 'land_size', 'loan_amount', 'market_trend']]
    y = df['risk_category']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    # Using RandomForest instead of DecisionTree for better performance and robustness
    clf = RandomForestClassifier(n_estimators=100, max_depth=10, class_weight='balanced', random_state=42)
    clf.fit(X_train, y_train)
    
    # Evaluate
    score = clf.score(X_test, y_test)
    print(f"Model Accuracy: {score:.4f}")
    
    # Save model and label encoder
    model_path = os.path.join(current_dir, 'model.joblib')
    le_path = os.path.join(current_dir, 'label_encoder.joblib')
    
    joblib.dump(clf, model_path)
    joblib.dump(le, le_path)
    print(f"Model saved to {model_path}")
    print(f"Label encoder saved to {le_path}")

if __name__ == '__main__':
    train_model()
