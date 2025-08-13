#!/usr/bin/env python3
"""
Debug script for the search endpoint
"""
import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    from models.db import db
    from models.lot import ParkingLot
    from models.spot import ParkingSpot
    from models.user import User
    from flask_jwt_extended import create_access_token
    
    app = create_app()
    
    with app.app_context():
        print("=== DEBUGGING SEARCH ENDPOINT ===")
        
        # Create a test user
        test_users = User.query.filter_by(role='user').all()
        if test_users:
            test_user = test_users[0]
            print(f"Using existing user: {test_user.username}")
        else:
            print("No users found in database")
            exit(1)
        
        # Create access token
        access_token = create_access_token(identity=test_user.public_id)
        
        # Test the search endpoint
        with app.test_client() as client:
            search_data = {
                'date': '2025-07-30',
                'startTime': '10:00',
                'endTime': '12:00',
                'location': 'Bandra'
            }
            
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            print(f"Sending request: {search_data}")
            
            response = client.post('/api/user/search', 
                                 data=json.dumps(search_data),
                                 headers=headers)
            
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.get_json()
                if isinstance(data, dict) and 'data' in data:
                    results = data['data']
                    print(f"Success! Found {len(results)} parking spots")
                    for spot in results[:2]:  # Show first 2 results
                        print(f"- {spot['name']}: ₹{spot['price_per_hour']}/hour")
                elif isinstance(data, list):
                    print(f"Success! Found {len(data)} parking spots")
                    for spot in data[:2]:  # Show first 2 results
                        print(f"- {spot['name']}: ₹{spot['price_per_hour']}/hour")
                else:
                    print(f"Unexpected response format: {data}")
            else:
                print(f"Error Response: {response.get_data(as_text=True)}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
