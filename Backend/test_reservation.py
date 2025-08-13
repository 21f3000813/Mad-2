#!/usr/bin/env python3
"""
Test script to debug reservation creation issue
"""
import requests
import json

def test_reservation_creation():
    base_url = "http://localhost:5000/api"
    
    print("=== Testing Reservation Creation ===")
    
    # Step 1: Login to get token
    print("1. Logging in...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{base_url}/auth/login", json=login_data)
        print(f"Login Status: {login_response.status_code}")
        
        if login_response.status_code != 200:
            print(f"Login failed: {login_response.text}")
            return
        
        token = login_response.json()["data"]["token"]
        print(f"Token obtained: {token[:50]}...")
        
        # Step 2: Get available lots
        print("\n2. Getting available lots...")
        headers = {"Authorization": f"Bearer {token}"}
        lots_response = requests.get(f"{base_url}/user/lots", headers=headers)
        print(f"Lots Status: {lots_response.status_code}")
        
        if lots_response.status_code != 200:
            print(f"Get lots failed: {lots_response.text}")
            return
        
        lots = lots_response.json()["data"]
        if not lots:
            print("No lots available!")
            return
        
        first_lot = lots[0]
        print(f"Using lot: {first_lot['name']} (ID: {first_lot['id']})")
        
        # Step 3: Create reservation
        print("\n3. Creating reservation...")
        reservation_data = {
            "lot_id": first_lot["id"],
            "vehicle_number": "MH01AB1234",
            "total_cost": 100,
            "notes": "Test reservation from script"
        }
        
        headers["Content-Type"] = "application/json"
        reservation_response = requests.post(
            f"{base_url}/user/reservations", 
            json=reservation_data, 
            headers=headers
        )
        
        print(f"Reservation Status: {reservation_response.status_code}")
        print(f"Reservation Response: {reservation_response.text}")
        
        if reservation_response.status_code == 201:
            print("✅ SUCCESS: Reservation created!")
        else:
            print("❌ FAILED: Reservation creation failed")
            
    except Exception as e:
        print(f"Test failed with exception: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_reservation_creation()
