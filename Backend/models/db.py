from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime
import redis
import os

# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()

# Redis connection with fallback
try:
    redis_client = redis.Redis(
        host=os.getenv('REDIS_HOST', 'localhost'),
        port=int(os.getenv('REDIS_PORT', 6379)),
        db=int(os.getenv('REDIS_DB', 0)),
        decode_responses=True,
        socket_connect_timeout=2,
        socket_timeout=2
    )
    # Test connection
    redis_client.ping()
    print("✅ Redis connection successful")
except Exception as e:
    print(f"⚠️  Redis not available: {e}")
    # Create a mock Redis client for development
    class MockRedis:
        def get(self, key):
            return None
        def setex(self, key, time, value):
            pass
        def delete(self, key):
            pass
        def ping(self):
            return True
    redis_client = MockRedis()

def init_db(app):
    """Initialize database with app context"""
    db.init_app(app)
    migrate.init_app(app, db)
    
    with app.app_context():
        # Import all models to ensure they're registered
        from .user import User
        from .lot import ParkingLot
        from .spot import ParkingSpot
        from .reservation import Reservation
        
        # Create all tables
        db.create_all()
        
        # Create default admin user if not exists
        create_default_admin()

def create_default_admin():
    """Create default admin user"""
    from .user import User
    from werkzeug.security import generate_password_hash
    
    # Check if admin exists first
    try:
        admin = User.query.filter_by(username='admin').first()
        if admin:
            print("Admin user already exists, skipping creation")
            return
    except Exception as e:
        print(f"Error checking for existing admin (likely new database): {str(e)}")
        # Continue with creation if there's an error checking
    
    # Create admin user with reminder preferences
    admin_user = User(
        username='admin',
        email='admin@parkingapp.com',
        role='admin',
        full_name='System Administrator',
        phone='1234567890',
        is_active=True,
        # Set reminder preferences for admin
        reminder_enabled=False,  # Admin doesn't need parking reminders
        reminder_time=18,
        reminder_email=False,
        reminder_sms=False,
        reminder_chat=False
    )
    
    # Set password using the method
    admin_user.set_password('admin123')
    
    try:
        db.session.add(admin_user)
        db.session.commit()
        print("Default admin user created successfully")
    except Exception as e:
        print(f"Error creating admin user: {str(e)}")
        db.session.rollback()
