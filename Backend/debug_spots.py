from models.db import db
from models.spot import ParkingSpot
from models.reservation import Reservation
from app import app

with app.app_context():
    # Check all reservations with 'reserved' status
    reservations = Reservation.query.filter_by(status='reserved').all()
    print('Reserved reservations:')
    for r in reservations:
        spot = ParkingSpot.query.get(r.spot_id)
        spot_status = spot.status if spot else "Not found"
        print(f'Reservation {r.id}: Spot {r.spot_id}, Spot Status: {spot_status}')
        
    print('\nAll spots status:')
    spots = ParkingSpot.query.all()
    for spot in spots:
        print(f'Spot {spot.id} ({spot.spot_number}): Status {spot.status}')
