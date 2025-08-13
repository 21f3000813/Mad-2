from .db import db
from datetime import datetime, timedelta
import uuid

class Reservation(db.Model):
    __tablename__ = 'reservations'
    
    id = db.Column(db.Integer, primary_key=True)
    reservation_id = db.Column(db.String(50), unique=True, nullable=False, default=lambda: str(uuid.uuid4())[:8].upper())
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spots.id'), nullable=False)
    lot_id = db.Column(db.Integer, db.ForeignKey('parking_lots.id'), nullable=False)
    
    # Timestamps
    parking_timestamp = db.Column(db.DateTime)  # When vehicle actually parked
    leaving_timestamp = db.Column(db.DateTime)  # When vehicle actually left
    reserved_at = db.Column(db.DateTime, default=datetime.utcnow)  # When reservation was made
    expires_at = db.Column(db.DateTime)  # When reservation expires if not used
    
    # Financial
    parking_cost = db.Column(db.Float, default=0.0)
    hourly_rate = db.Column(db.Float, nullable=False)  # Rate at time of booking
    
    # Status: 'reserved', 'active', 'completed', 'cancelled', 'expired'
    status = db.Column(db.String(20), nullable=False, default='reserved')
    
    # Additional info
    vehicle_number = db.Column(db.String(20))
    notes = db.Column(db.Text)
    payment_status = db.Column(db.String(20), default='pending')  # 'pending', 'paid', 'failed'
    payment_method = db.Column(db.String(50))
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __init__(self, **kwargs):
        super(Reservation, self).__init__(**kwargs)
        if not self.reservation_id:
            self.reservation_id = str(uuid.uuid4())[:8].upper()
        # Set expiration time (30 minutes after reservation)
        if not self.expires_at:
            self.expires_at = datetime.utcnow() + timedelta(minutes=30)
    
    def check_in(self, vehicle_number=None):
        """Check in - mark as active and occupy the spot"""
        print(f"DEBUG: check_in called for reservation {self.id}, current status: {self.status}")
        
        if self.status != 'reserved':
            print(f"DEBUG: Cannot check in - status is {self.status}, not 'reserved'")
            return False, "Can only check in reserved spots"
        
        if datetime.utcnow() > self.expires_at:
            print(f"DEBUG: Reservation expired - current time: {datetime.utcnow()}, expires at: {self.expires_at}")
            self.status = 'expired'
            db.session.commit()
            return False, "Reservation has expired"
        
        print(f"DEBUG: About to occupy spot {self.spot_id}")
        
        # Occupy the spot
        if not self.spot.occupy():
            print(f"DEBUG: Failed to occupy spot {self.spot_id}")
            return False, "Spot is no longer available"
        
        print(f"DEBUG: Spot occupied successfully, updating reservation status")
        
        self.status = 'active'
        self.parking_timestamp = datetime.utcnow()
        if vehicle_number:
            self.vehicle_number = vehicle_number
        
        print(f"DEBUG: About to commit changes to database")
        db.session.commit()
        print(f"DEBUG: Check-in completed successfully")
        return True, "Successfully checked in"
    
    def check_out(self):
        """Check out - calculate cost and complete reservation"""
        if self.status != 'active':
            return False, "Can only check out active reservations"
        
        # Release the spot
        if not self.spot.release():
            return False, "Error releasing the spot"
        
        self.leaving_timestamp = datetime.utcnow()
        self.status = 'completed'
        
        # Calculate cost
        self.calculate_cost()
        
        db.session.commit()
        return True, "Successfully checked out"
    
    def cancel(self):
        """Cancel reservation"""
        if self.status == 'active':
            # If active, release the spot
            self.spot.release()
        elif self.status not in ['reserved', 'active']:
            return False, "Cannot cancel this reservation"
        
        self.status = 'cancelled'
        db.session.commit()
        return True, "Reservation cancelled successfully"
    
    def calculate_cost(self):
        """Calculate parking cost based on duration"""
        if not self.parking_timestamp or not self.leaving_timestamp:
            return 0
        
        duration = self.leaving_timestamp - self.parking_timestamp
        hours = duration.total_seconds() / 3600
        
        # Minimum 1 hour charge
        if hours < 1:
            hours = 1
        else:
            # Round up to next hour
            hours = int(hours) + (1 if hours % 1 > 0 else 0)
        
        self.parking_cost = hours * self.hourly_rate
        return self.parking_cost
    
    def get_duration_hours(self):
        """Get duration in hours"""
        if not self.parking_timestamp or not self.leaving_timestamp:
            return None
        
        duration = self.leaving_timestamp - self.parking_timestamp
        return duration.total_seconds() / 3600
    
    def get_current_duration(self):
        """Get current duration for active reservations"""
        if self.status != 'active' or not self.parking_timestamp:
            return None
        
        duration = datetime.utcnow() - self.parking_timestamp
        return duration.total_seconds() / 3600
    
    def get_estimated_cost(self):
        """Get estimated cost for active reservations"""
        current_duration = self.get_current_duration()
        if current_duration is None:
            return 0
        
        hours = max(1, int(current_duration) + (1 if current_duration % 1 > 0 else 0))
        return hours * self.hourly_rate
    
    def is_expired(self):
        """Check if reservation has expired"""
        return self.status == 'reserved' and datetime.utcnow() > self.expires_at
    
    def extend_reservation(self, minutes=30):
        """Extend reservation expiry time"""
        if self.status == 'reserved':
            self.expires_at = self.expires_at + timedelta(minutes=minutes)
            db.session.commit()
            return True
        return False
    
    def to_dict(self, include_related=False):
        """Convert reservation object to dictionary"""
        data = {
            'id': self.id,
            'reservation_id': self.reservation_id,
            'user_id': self.user_id,
            'spot_id': self.spot_id,
            'lot_id': self.lot_id,
            'parking_timestamp': self.parking_timestamp.isoformat() if self.parking_timestamp else None,
            'leaving_timestamp': self.leaving_timestamp.isoformat() if self.leaving_timestamp else None,
            'reserved_at': self.reserved_at.isoformat() if self.reserved_at else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None,
            'parking_cost': self.parking_cost,
            'hourly_rate': self.hourly_rate,
            'status': self.status,
            'vehicle_number': self.vehicle_number,
            'notes': self.notes,
            'payment_status': self.payment_status,
            'payment_method': self.payment_method,
            'duration_hours': self.get_duration_hours(),
            'estimated_cost': self.get_estimated_cost() if self.status == 'active' else self.parking_cost
        }
        
        if include_related:
            data['user'] = self.user.to_dict() if self.user else None
            data['spot'] = self.spot.to_dict() if self.spot else None
            data['lot'] = self.lot.to_dict() if self.lot else None
        
        return data
    
    def __repr__(self):
        return f'<Reservation {self.reservation_id} - {self.status}>'
