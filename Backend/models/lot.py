from .db import db
from datetime import datetime

class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    prime_location_name = db.Column(db.String(150), nullable=False)
    address = db.Column(db.Text, nullable=False)
    pin_code = db.Column(db.String(10), nullable=False)
    price_per_hour = db.Column(db.Float, nullable=False)
    number_of_spots = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text)
    latitude = db.Column(db.Float)  # For future map integration
    longitude = db.Column(db.Float)  # For future map integration
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    parking_spots = db.relationship('ParkingSpot', backref='lot', lazy=True, cascade='all, delete-orphan')
    reservations = db.relationship('Reservation', backref='lot', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(ParkingLot, self).__init__(**kwargs)
        # Note: Parking spots will be created after the lot is saved to get the ID
    
    def create_parking_spots(self):
        """Create parking spots for this lot"""
        from .spot import ParkingSpot
        
        # Only create if we have an ID and no existing spots
        if not self.id or self.parking_spots:
            return
            
        spots = []
        for i in range(1, self.number_of_spots + 1):
            spot = ParkingSpot(
                lot_id=self.id,
                spot_number=f"{self.name}-{i:03d}",
                status='A'  # Available by default
            )
            spots.append(spot)
        
        db.session.add_all(spots)
        db.session.commit()
    
    def get_available_spots_count(self):
        """Get count of available spots"""
        return len([spot for spot in self.parking_spots if spot.status == 'A'])
    
    def get_occupied_spots_count(self):
        """Get count of occupied spots"""
        return len([spot for spot in self.parking_spots if spot.status == 'O'])
    
    def get_utilization_rate(self):
        """Calculate utilization rate as percentage"""
        if self.number_of_spots == 0:
            return 0
        occupied = self.get_occupied_spots_count()
        return round((occupied / self.number_of_spots) * 100, 2)
    
    def get_available_spot(self):
        """Get first available spot in this lot"""
        for spot in self.parking_spots:
            if spot.status == 'A':
                return spot
        return None
    
    def can_be_deleted(self):
        """Check if lot can be deleted (no occupied spots and no reservations)"""
        # Check if any spots are occupied
        if self.get_occupied_spots_count() > 0:
            return False
        
        # Check if there are any reservations for this lot
        from .reservation import Reservation
        from .spot import ParkingSpot
        
        reservations_count = Reservation.query.join(ParkingSpot).filter(
            ParkingSpot.lot_id == self.id
        ).count()
        
        return reservations_count == 0
    
    def update_spot_count(self, new_count):
        """Update number of spots in the lot"""
        current_count = len(self.parking_spots)
        
        if new_count > current_count:
            # Add new spots
            from .spot import ParkingSpot
            for i in range(current_count + 1, new_count + 1):
                spot = ParkingSpot(
                    lot_id=self.id,
                    spot_number=f"{self.name}-{i:03d}",
                    status='A'
                )
                db.session.add(spot)
        elif new_count < current_count:
            # Remove spots (only if they're available)
            spots_to_remove = self.parking_spots[new_count:]
            for spot in spots_to_remove:
                if spot.status == 'O':
                    return False, "Cannot reduce spots: Some spots are occupied"
                db.session.delete(spot)
        
        self.number_of_spots = new_count
        db.session.commit()
        return True, "Spot count updated successfully"
    
    def to_dict(self, include_spots=False):
        """Convert lot object to dictionary"""
        data = {
            'id': self.id,
            'name': self.name,
            'prime_location_name': self.prime_location_name,
            'address': self.address,
            'pin_code': self.pin_code,
            'price_per_hour': self.price_per_hour,
            'number_of_spots': self.number_of_spots,
            'description': self.description,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'available_spots': self.get_available_spots_count(),
            'occupied_spots': self.get_occupied_spots_count(),
            'utilization_rate': self.get_utilization_rate()
        }
        
        if include_spots:
            data['parking_spots'] = [spot.to_dict() for spot in self.parking_spots]
        
        return data
    
    def __repr__(self):
        return f'<ParkingLot {self.name}>'
