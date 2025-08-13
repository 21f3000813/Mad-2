from .db import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from flask_jwt_extended import create_access_token
import uuid

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    public_id = db.Column(db.String(50), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='user')  # 'admin' or 'user'
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    
    # Reminder preferences
    reminder_enabled = db.Column(db.Boolean, default=True)
    reminder_time = db.Column(db.Integer, default=18)  # Hour in 24h format (18 = 6 PM)
    reminder_email = db.Column(db.Boolean, default=True)
    reminder_sms = db.Column(db.Boolean, default=False)
    reminder_chat = db.Column(db.Boolean, default=False)
    last_reminder_sent = db.Column(db.DateTime)
    
    # Relationships
    reservations = db.relationship('Reservation', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if not self.public_id:
            self.public_id = str(uuid.uuid4())
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def generate_token(self):
        """Generate JWT token for user"""
        additional_claims = {
            "user_id": self.id,
            "public_id": self.public_id,
            "role": self.role,
            "username": self.username
        }
        return create_access_token(
            identity=self.public_id,
            additional_claims=additional_claims
        )
    
    def is_admin(self):
        """Check if user is admin"""
        return self.role == 'admin'
    
    def update_last_login(self):
        """Update last login timestamp"""
        self.last_login = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self, include_sensitive=False):
        """Convert user object to dictionary"""
        data = {
            'id': self.id,
            'public_id': self.public_id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'phone': self.phone,
            'role': self.role,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'total_reservations': len(self.reservations) if self.reservations else 0,
            'reminder_preferences': {
                'enabled': self.reminder_enabled,
                'time': self.reminder_time,
                'email': self.reminder_email,
                'sms': self.reminder_sms,
                'chat': self.reminder_chat,
                'last_sent': self.last_reminder_sent.isoformat() if self.last_reminder_sent else None
            }
        }
        
        if not include_sensitive:
            # Remove sensitive information for general use
            data.pop('email', None)
            data.pop('phone', None)
        
        return data
    
    def get_active_reservations(self):
        """Get user's active reservations"""
        from .reservation import Reservation
        return Reservation.query.filter_by(
            user_id=self.id,
            status='active'
        ).all()
    
    def get_reservation_history(self, limit=10):
        """Get user's reservation history"""
        from .reservation import Reservation
        return Reservation.query.filter_by(user_id=self.id)\
                               .order_by(Reservation.created_at.desc())\
                               .limit(limit).all()
    
    def __repr__(self):
        return f'<User {self.username}>'
