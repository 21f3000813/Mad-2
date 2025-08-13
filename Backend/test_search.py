#!/usr/bin/env python3
"""
Test script for the search endpoint
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    from models.db import db
    from models.lot import ParkingLot
    from models.spot import ParkingSpot
    
    app = create_app()
    
    with app.app_context():
        print("=== TESTING SEARCH FUNCTIONALITY ===")
        
        # Check if lots exist
        lots = ParkingLot.query.filter_by(is_active=True).all()
        print(f"Active parking lots: {len(lots)}")
        
        if lots:
            print("Sample lots:")
            for lot in lots[:3]:
                available_spots = ParkingSpot.query.filter_by(
                    lot_id=lot.id,
                    status='A'
                ).count()
                print(f"- {lot.name}: {available_spots} available spots")
        
        # Test the search logic
        from datetime import datetime
        
        search_date = '2025-07-30'
        start_time = '10:00'
        end_time = '12:00'
        location = 'Bandra'
        
        # Build query for parking lots
        query = ParkingLot.query.filter_by(is_active=True)
        
        # Filter by location if provided
        if location:
            query = query.filter(
                db.or_(
                    ParkingLot.name.ilike(f'{location}%'),
                    ParkingLot.prime_location_name.ilike(f'{location}%'),
                    ParkingLot.address.ilike(f'%{location}%')
                )
            )
        
        filtered_lots = query.all()
        print(f"\nLots matching '{location}': {len(filtered_lots)}")
        
        for lot in filtered_lots:
            available_spots = ParkingSpot.query.filter_by(
                lot_id=lot.id,
                status='A'
            ).count()
            
            # Calculate cost
            try:
                start_datetime = datetime.strptime(f"{search_date} {start_time}", '%Y-%m-%d %H:%M')
                end_datetime = datetime.strptime(f"{search_date} {end_time}", '%Y-%m-%d %H:%M')
                duration_hours = (end_datetime - start_datetime).total_seconds() / 3600
                total_cost = duration_hours * lot.price_per_hour
                
                print(f"- {lot.name}: {available_spots} spots, ₹{total_cost:.2f} for {duration_hours} hours")
            except Exception as e:
                print(f"- {lot.name}: {available_spots} spots, error calculating cost: {e}")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
