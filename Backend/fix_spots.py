from models.db import db
from models.spot import ParkingSpot
from models.reservation import Reservation
from app import app

with app.app_context():
    print("Fixing spot statuses for reserved reservations...")
    
    # Get all reservations with 'reserved' status
    reserved_reservations = Reservation.query.filter_by(status='reserved').all()
    
    print(f"Found {len(reserved_reservations)} reserved reservations")
    
    for reservation in reserved_reservations:
        spot = ParkingSpot.query.get(reservation.spot_id)
        if spot and spot.status == 'O':
            print(f"Fixing spot {spot.id} ({spot.spot_number}) - changing from O to A")
            spot.status = 'A'
    
    # Keep spots occupied for active reservations
    active_reservations = Reservation.query.filter_by(status='active').all()
    print(f"Found {len(active_reservations)} active reservations")
    
    for reservation in active_reservations:
        spot = ParkingSpot.query.get(reservation.spot_id)
        if spot:
            print(f"Keeping spot {spot.id} ({spot.spot_number}) as occupied for active reservation")
            spot.status = 'O'
    
    db.session.commit()
    print("Database updated successfully!")
    
    # Verify the changes
    print("\nVerification:")
    reserved_with_occupied_spots = 0
    reserved_reservations = Reservation.query.filter_by(status='reserved').all()
    for r in reserved_reservations:
        spot = ParkingSpot.query.get(r.spot_id)
        if spot and spot.status == 'O':
            reserved_with_occupied_spots += 1
    
    print(f"Reserved reservations with occupied spots: {reserved_with_occupied_spots}")
    print("Fix complete!")
