import requests
import json

base_url = "http://127.0.0.1:8000"

records_to_add = [
    {
        "crop_type": "Wheat",
        "rainfall": 800,
        "land_size": 5.0,
        "loan_amount": 100000,
        "market_trend": 7
    },
    {
        "crop_type": "Rice",
        "rainfall": 1200,
        "land_size": 15.0,
        "loan_amount": 400000,
        "market_trend": 5
    },
    {
        "crop_type": "Cotton",
        "rainfall": 300,
        "land_size": 2.0,
        "loan_amount": 150000,
        "market_trend": 3
    },
    {
        "crop_type": "Sugarcane",
        "rainfall": 900,
        "land_size": 20.0,
        "loan_amount": 500000,
        "market_trend": 9
    },
    {
        "crop_type": "Wheat",
        "rainfall": 450,
        "land_size": 3.5,
        "loan_amount": 80000,
        "market_trend": 6
    }
]

print("Adding records...")
for idx, data in enumerate(records_to_add):
    try:
        res = requests.post(f"{base_url}/api/predict", json=data)
        if res.status_code == 200:
            print(f"Added record {idx+1}")
        else:
            print(f"Failed to add record {idx+1}: {res.text}")
    except Exception as e:
        print(f"Error: {e}")

# Fetch all to get IDs
try:
    res = requests.get(f"{base_url}/api/records")
    records = res.json()
    if len(records) >= 3:
        # Update a few statuses
        requests.put(f"{base_url}/api/records/{records[0]['id']}/status", json={"status": "Approved"})
        requests.put(f"{base_url}/api/records/{records[1]['id']}/status", json={"status": "Rejected"})
        requests.put(f"{base_url}/api/records/{records[2]['id']}/status", json={"status": "Hold"})
        print("Updated statuses for a few records to simulate bank actions.")
except Exception as e:
    print(f"Error updating statuses: {e}")
