from celery_tasks import celery_app, send_email, send_google_chat_notification, send_sms_notification
from models.db import db
from models.user import User
from models.lot import ParkingLot
from models.spot import ParkingSpot
from models.reservation import Reservation
from datetime import datetime, timedelta
from flask import Flask
import os

@celery_app.task
def send_daily_reminders():
    """Send daily reminders to users based on their preferences and activity"""
    try:
        # Create Flask app context for database access
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///parking_app.db')
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        
        with app.app_context():
            current_time = datetime.utcnow()
            current_hour = current_time.hour + 5.5  # Convert to IST (rough conversion)
            if current_hour >= 24:
                current_hour -= 24
            
            print(f"Running daily reminders at {current_time} (IST hour: {int(current_hour)})")
            
            # Find users who haven't made a reservation in the last 7 days AND have reminders enabled
            seven_days_ago = current_time - timedelta(days=7)
            
            # Get inactive users with reminder preferences
            inactive_users = db.session.query(User).filter(
                User.role == 'user',
                User.is_active == True,
                User.reminder_enabled == True,
                ~User.id.in_(
                    db.session.query(Reservation.user_id).filter(
                        Reservation.created_at >= seven_days_ago
                    )
                )
            ).all()
            
            print(f"Found {len(inactive_users)} inactive users with reminders enabled")
            
            # Get available parking lots with their information
            available_lots = ParkingLot.query.filter_by(is_active=True).all()
            available_lots_info = []
            
            for lot in available_lots:
                available_spots = lot.get_available_spots_count()
                if available_spots > 0:
                    available_lots_info.append({
                        'name': lot.name,
                        'location': lot.prime_location_name,
                        'address': lot.address,
                        'available_spots': available_spots,
                        'total_spots': lot.number_of_spots,
                        'price': lot.price_per_hour,
                        'id': lot.id
                    })
            
            if not available_lots_info:
                print("No available parking lots for reminders")
                return "No available parking lots"
            
            print(f"Found {len(available_lots_info)} parking lots with available spots")
            
            # Send reminders to eligible users
            reminder_count = 0
            
            for user in inactive_users:
                try:
                    # Check if user already received a reminder today
                    if user.last_reminder_sent:
                        last_sent_date = user.last_reminder_sent.date()
                        today_date = current_time.date()
                        if last_sent_date == today_date:
                            print(f"Skipping {user.username} - already sent reminder today")
                            continue
                    
                    # Send reminder based on user preferences
                    success = send_user_reminder(user, available_lots_info)
                    
                    if success:
                        # Update last reminder sent time
                        user.last_reminder_sent = current_time
                        db.session.commit()
                        reminder_count += 1
                        print(f"✅ Sent reminder to {user.username} ({user.email})")
                    else:
                        print(f"❌ Failed to send reminder to {user.username}")
                
                except Exception as e:
                    print(f"Failed to send reminder to user {user.username}: {str(e)}")
                    continue
            
            # Check for new parking lots created by admin in the last day
            yesterday = current_time - timedelta(days=1)
            new_lots_today = ParkingLot.query.filter(
                ParkingLot.created_at >= yesterday,
                ParkingLot.is_active == True
            ).all()
            
            new_lot_notifications = 0
            if new_lots_today:
                print(f"Found {len(new_lots_today)} new parking lots created recently")
                
                # Send notifications about new lots to all active users who have reminders enabled
                all_active_users = User.query.filter_by(
                    role='user', 
                    is_active=True,
                    reminder_enabled=True
                ).all()
                
                for user in all_active_users:
                    try:
                        success = send_new_lots_notification(user, new_lots_today)
                        if success:
                            new_lot_notifications += 1
                    except Exception as e:
                        print(f"Failed to send new lot notification to {user.username}: {str(e)}")
                        continue
            
            result_message = f"Daily reminders sent to {reminder_count} users."
            if new_lot_notifications > 0:
                result_message += f" New lots notifications sent to {new_lot_notifications} users."
            
            print(f"Task completed: {result_message}")
            return result_message
    
    except Exception as e:
        error_msg = f"Failed to send daily reminders: {str(e)}"
        print(error_msg)
        return error_msg


def send_user_reminder(user, available_lots_info):
    """Send personalized reminder to a user based on their preferences"""
    try:
        # Create personalized message
        message = f"""
        Hi {user.full_name},
        
        We noticed you haven't booked a parking spot recently. 
        Here are some available parking options for you:
        
        """
        
        # Add top 3 available lots
        for lot in available_lots_info[:3]:  # Show top 3 lots
            message += f"""
        📍 {lot['name']} - {lot['location']}
           Available spots: {lot['available_spots']}/{lot['total_spots']}
           Price: ₹{lot['price']}/hour
           Address: {lot['address']}
        """
        
        message += """
        
        Book your parking spot now to secure your space!
        Visit our app to make a reservation.
        
        Best regards,
        Vehicle Parking App Team
        """
        
        # HTML version for email
        html_message = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px;">
                    <h2 style="margin: 0;">🚗 Parking Reminder</h2>
                    <p style="margin: 10px 0 0 0;">Available parking spots near you</p>
                </div>
                
                <p style="font-size: 16px;">Hi <strong>{user.full_name}</strong>,</p>
                
                <p>We noticed you haven't booked a parking spot recently. Here are some available parking options for you:</p>
                
                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 8px; margin: 20px 0;">
        """
        
        for lot in available_lots_info[:3]:
            html_message += f"""
            <div style="margin-bottom: 15px; padding: 15px; border-left: 4px solid #007bff; background: white; border-radius: 5px;">
                <h4 style="margin: 0; color: #007bff;">📍 {lot['name']}</h4>
                <p style="margin: 5px 0;"><strong>Location:</strong> {lot['location']}</p>
                <p style="margin: 5px 0;"><strong>Address:</strong> {lot['address']}</p>
                <p style="margin: 5px 0;"><strong>Available spots:</strong> {lot['available_spots']}/{lot['total_spots']}</p>
                <p style="margin: 5px 0;"><strong>Price:</strong> ₹{lot['price']}/hour</p>
            </div>
            """
        
        html_message += """
                </div>
                
                <p>Book your parking spot now to secure your space!</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="#" style="display: inline-block; padding: 12px 30px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Book Now</a>
                </div>
                
                <p style="color: #666; font-size: 14px;">
                    Best regards,<br>
                    Vehicle Parking App Team<br>
                    <small>You received this because you have parking reminders enabled. You can disable them in your profile settings.</small>
                </p>
            </div>
        </body>
        </html>
        """
        
        success_count = 0
        
        # Send email notification if enabled
        if user.reminder_email and user.email:
            email_sent = send_email(
                to_email=user.email,
                subject="🚗 Available Parking Spots - Book Now!",
                html_content=html_message,
                text_content=message
            )
            
            if email_sent:
                success_count += 1
                print(f"📧 Email reminder sent to {user.email}")
            else:
                print(f"❌ Failed to send email to {user.email}")
        
        # Send Google Chat notification if enabled and webhook is configured
        if user.reminder_chat:
            webhook_url = os.getenv('GOOGLE_CHAT_WEBHOOK_URL')
            if webhook_url:
                chat_message = f"🚗 Parking Reminder for {user.full_name}\n\n{len(available_lots_info)} parking lots are available. Book now!"
                chat_sent = send_google_chat_notification(webhook_url, chat_message)
                if chat_sent:
                    success_count += 1
                    print(f"💬 Google Chat reminder sent for {user.username}")
        
        # Send SMS notification if enabled
        if user.reminder_sms and user.phone:
            sms_message = f"Hi {user.full_name}, {len(available_lots_info)} parking lots are available. Book your spot now! - Vehicle Parking App"
            sms_sent = send_sms_notification(user.phone, sms_message)
            if sms_sent:
                success_count += 1
                print(f"📱 SMS reminder sent to {user.phone}")
        
        return success_count > 0
        
    except Exception as e:
        print(f"Error sending reminder to {user.username}: {str(e)}")
        return False


def send_new_lots_notification(user, new_lots):
    """Send notification about new parking lots to user"""
    try:
        new_lots_message = f"""
        Hi {user.full_name},
        
        Great news! New parking lots have been added to our network:
        """
        
        for lot in new_lots:
            new_lots_message += f"""
        🆕 {lot.name} - {lot.prime_location_name}
           {lot.number_of_spots} total spots available
           Price: ₹{lot.price_per_hour}/hour
           Address: {lot.address}
        """
        
        new_lots_message += """
        
        Check them out and book your spot today!
        
        Best regards,
        Vehicle Parking App Team
        """
        
        # HTML version
        html_message = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: linear-gradient(135deg, #28a745 0%, #20c997 100%); color: white; padding: 20px; border-radius: 10px; text-align: center; margin-bottom: 20px;">
                    <h2 style="margin: 0;">🆕 New Parking Lots Available!</h2>
                </div>
                
                <p style="font-size: 16px;">Hi <strong>{user.full_name}</strong>,</p>
                <p>Great news! New parking lots have been added to our network:</p>
                
                <div style="background-color: #f8f9fa; padding: 15px; border-radius: 8px; margin: 20px 0;">
        """
        
        for lot in new_lots:
            html_message += f"""
            <div style="margin-bottom: 15px; padding: 15px; border-left: 4px solid #28a745; background: white; border-radius: 5px;">
                <h4 style="margin: 0; color: #28a745;">🆕 {lot.name}</h4>
                <p style="margin: 5px 0;"><strong>Location:</strong> {lot.prime_location_name}</p>
                <p style="margin: 5px 0;"><strong>Address:</strong> {lot.address}</p>
                <p style="margin: 5px 0;"><strong>Total spots:</strong> {lot.number_of_spots}</p>
                <p style="margin: 5px 0;"><strong>Price:</strong> ₹{lot.price_per_hour}/hour</p>
            </div>
            """
        
        html_message += """
                </div>
                
                <p>Check them out and book your spot today!</p>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="#" style="display: inline-block; padding: 12px 30px; background-color: #28a745; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Explore New Lots</a>
                </div>
            </div>
        </body>
        </html>
        """
        
        # Send email notification
        if user.email:
            return send_email(
                to_email=user.email,
                subject="🆕 New Parking Lots Available!",
                html_content=html_message,
                text_content=new_lots_message
            )
        
        return False
    
    except Exception as e:
        print(f"Error sending new lots notification to {user.username}: {str(e)}")
        return False
