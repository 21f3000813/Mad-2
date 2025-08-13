#!/usr/bin/env python3
"""
Script to check current parking lots and spots in the database
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from models.db import db
from models.lot import ParkingLot
from models.spot import ParkingSpot

def check_database():
    app = create_app()
    
    with app.app_context():
        print("=== PARKING LOTS IN DATABASE ===")
        lots = ParkingLot.query.all()
        
        if not lots:
            print("No parking lots found in database!")
            return
        
        print(f"Total parking lots: {len(lots)}")
        print()
        
        for lot in lots:
            print(f"ID: {lot.id}")
            print(f"Name: {lot.name}")
            print(f"Location: {lot.prime_location_name}")
            print(f"Address: {lot.address}")
            print(f"Price per hour: ₹{lot.price_per_hour}")
            print(f"Total spots: {lot.number_of_spots}")
            
            # Check actual spots created
            spots = ParkingSpot.query.filter_by(lot_id=lot.id).all()
            available_spots = [s for s in spots if s.status == 'A']
            occupied_spots = [s for s in spots if s.status == 'O']
            
            print(f"Actual spots created: {len(spots)}")
            print(f"Available spots: {len(available_spots)}")
            print(f"Occupied spots: {len(occupied_spots)}")
            print(f"Status values found: {set([s.status for s in spots])}")
            print("-" * 50)
        
        print("\n=== PARKING SPOTS SUMMARY ===")
        total_spots = ParkingSpot.query.count()
        available_count = ParkingSpot.query.filter_by(status='A').count()
        occupied_count = ParkingSpot.query.filter_by(status='O').count()
        
        print(f"Total spots in database: {total_spots}")
        print(f"Available spots (status='A'): {available_count}")
        print(f"Occupied spots (status='O'): {occupied_count}")
        
        # Check if there are other status values
        all_statuses = db.session.query(ParkingSpot.status).distinct().all()
        print(f"All status values in use: {[s[0] for s in all_statuses]}")

if __name__ == "__main__":
    check_database()
