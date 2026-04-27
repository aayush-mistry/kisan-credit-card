import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_samples=5000):
    np.random.seed(42)
    
    crops = ['Wheat', 'Rice', 'Cotton', 'Sugarcane']
    crop_type = np.random.choice(crops, num_samples)
    
    # Rainfall in mm (200 to 1500)
    rainfall = np.random.randint(200, 1500, num_samples)
    
    # Land size in acres (1 to 20)
    land_size = np.random.uniform(1, 20, num_samples)
    
    # Loan amount in INR (skewed so most are small, max capped below 100000000)
    base_loans = np.random.exponential(scale=300000, size=num_samples)
    loan_amount = np.clip(base_loans, 10000, 99999999).astype(int)
    
    # Market trend (1 to 10)
    market_trend = np.random.randint(1, 11, num_samples)
    
    # Add derived feature loan_per_acre
    loan_per_acre = loan_amount / land_size
    
    risk_category = []
    
    # Calculate realistic agricultural risk
    for i in range(num_samples):
        # High Risk conditions
        if (loan_per_acre[i] > 100000) or (rainfall[i] < 300) or (rainfall[i] > 2000) or (market_trend[i] <= 3):
            risk_category.append(2) # 2 = High Risk
        # Medium Risk conditions
        elif (loan_per_acre[i] > 50000) or (rainfall[i] < 500) or (rainfall[i] > 1500) or (market_trend[i] <= 6):
            risk_category.append(1) # 1 = Medium Risk
        # Low Risk conditions (good conditions)
        else:
            risk_category.append(0) # 0 = Low Risk
            
    df = pd.DataFrame({
        'crop_type': crop_type,
        'rainfall': rainfall,
        'land_size': np.round(land_size, 2),
        'loan_amount': loan_amount,
        'loan_per_acre': np.round(loan_per_acre, 2),
        'market_trend': market_trend,
        'risk_category': risk_category
    })
    
    return df

if __name__ == '__main__':
    df = generate_synthetic_data()
    output_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, 'farmer_data.csv')
    df.to_csv(output_path, index=False)
    print(f"Generated synthetic data with {len(df)} records at {output_path}")
    print(df['risk_category'].value_counts())
