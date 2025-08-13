from celery_tasks import celery_app, send_email
from models.db import db
from models.user import User
from models.lot import ParkingLot
from models.reservation import Reservation
from datetime import datetime, timedelta
from flask import Flask
import os
import csv
import tempfile
from collections import defaultdict

@celery_app.task
def send_monthly_reports():
    """Send monthly activity reports to all users"""
    try:
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///parking_app.db')
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        
        with app.app_context():
            # Calculate date range for last month
            today = datetime.utcnow()
            first_day_this_month = today.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            last_day_last_month = first_day_this_month - timedelta(days=1)
            first_day_last_month = last_day_last_month.replace(day=1)
            
            month_name = last_day_last_month.strftime("%B %Y")
            
            # Get all active users
            users = User.query.filter_by(role='user', is_active=True).all()
            
            reports_sent = 0
            
            for user in users:
                try:
                    # Get user's reservations for last month
                    user_reservations = Reservation.query.filter(
                        Reservation.user_id == user.id,
                        Reservation.created_at >= first_day_last_month,
                        Reservation.created_at <= last_day_last_month
                    ).all()
                    
                    if not user_reservations:
                        # Send "no activity" report
                        send_no_activity_report(user, month_name)
                        continue
                    
                    # Calculate statistics
                    total_reservations = len(user_reservations)
                    completed_reservations = [r for r in user_reservations if r.status == 'completed']
                    cancelled_reservations = [r for r in user_reservations if r.status == 'cancelled']
                    
                    total_spent = sum([r.parking_cost for r in completed_reservations if r.parking_cost])
                    total_hours = sum([r.get_duration_hours() for r in completed_reservations if r.get_duration_hours()])
                    
                    # Most used parking lots
                    lot_usage = defaultdict(int)
                    lot_names = {}
                    
                    for reservation in user_reservations:
                        if reservation.lot:
                            lot_usage[reservation.lot_id] += 1
                            lot_names[reservation.lot_id] = reservation.lot.name
                    
                    most_used_lot = max(lot_usage.items(), key=lambda x: x[1]) if lot_usage else None
                    
                    # Peak usage times
                    hourly_usage = defaultdict(int)
                    for reservation in completed_reservations:
                        if reservation.parking_timestamp:
                            hour = reservation.parking_timestamp.hour
                            hourly_usage[hour] += 1
                    
                    peak_hour = max(hourly_usage.items(), key=lambda x: x[1]) if hourly_usage else None
                    
                    # Generate HTML report
                    html_report = generate_monthly_report_html(
                        user=user,
                        month_name=month_name,
                        total_reservations=total_reservations,
                        completed_reservations=len(completed_reservations),
                        cancelled_reservations=len(cancelled_reservations),
                        total_spent=total_spent,
                        total_hours=total_hours,
                        most_used_lot=lot_names.get(most_used_lot[0]) if most_used_lot else None,
                        most_used_lot_count=most_used_lot[1] if most_used_lot else 0,
                        peak_hour=f"{peak_hour[0]:02d}:00" if peak_hour else None,
                        reservations=user_reservations
                    )
                    
                    # Send email with report
                    email_sent = send_email(
                        to_email=user.email,
                        subject=f"📊 Your Parking Report for {month_name}",
                        html_content=html_report,
                        text_content=f"Your parking report for {month_name} is attached."
                    )
                    
                    if email_sent:
                        reports_sent += 1
                
                except Exception as e:
                    print(f"Failed to send report to user {user.username}: {str(e)}")
                    continue
            
            return f"Monthly reports sent to {reports_sent} users for {month_name}"
    
    except Exception as e:
        print(f"Failed to send monthly reports: {str(e)}")
        return f"Failed: {str(e)}"

def send_no_activity_report(user, month_name):
    """Send report for users with no activity"""
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
            <h2 style="color: #2c3e50;">📊 Your Parking Report for {month_name}</h2>
            
            <p>Hi <strong>{user.full_name}</strong>,</p>
            
            <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; text-align: center;">
                <h3 style="color: #6c757d;">No Parking Activity</h3>
                <p>You didn't make any parking reservations in {month_name}.</p>
                <p>We miss you! Come back and book a parking spot today.</p>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="#" style="display: inline-block; padding: 12px 30px; background-color: #007bff; color: white; text-decoration: none; border-radius: 5px; font-weight: bold;">Book Parking Now</a>
            </div>
            
            <p style="color: #666; font-size: 14px;">
                Best regards,<br>
                Vehicle Parking App Team
            </p>
        </div>
    </body>
    </html>
    """
    
    send_email(
        to_email=user.email,
        subject=f"📊 Your Parking Report for {month_name}",
        html_content=html_content
    )

def generate_monthly_report_html(user, month_name, total_reservations, completed_reservations, 
                                 cancelled_reservations, total_spent, total_hours, most_used_lot, 
                                 most_used_lot_count, peak_hour, reservations):
    """Generate HTML report for user"""
    
    average_cost_per_hour = total_spent / total_hours if total_hours > 0 else 0
    completion_rate = (completed_reservations / total_reservations) * 100 if total_reservations > 0 else 0
    
    # Generate reservations table
    reservations_table = ""
    for reservation in reservations[-10:]:  # Show last 10 reservations
        status_color = {
            'completed': '#28a745',
            'cancelled': '#dc3545',
            'active': '#007bff',
            'reserved': '#ffc107'
        }.get(reservation.status, '#6c757d')
        
        reservations_table += f"""
        <tr>
            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{reservation.reservation_id}</td>
            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{reservation.lot.name if reservation.lot else 'N/A'}</td>
            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{reservation.created_at.strftime('%d/%m/%Y')}</td>
            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                <span style="background-color: {status_color}; color: white; padding: 2px 8px; border-radius: 3px; font-size: 12px;">
                    {reservation.status.title()}
                </span>
            </td>
            <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">₹{reservation.parking_cost or 0:.2f}</td>
        </tr>
        """
    
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
        <div style="max-width: 800px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; border-radius: 10px; text-align: center; margin-bottom: 30px;">
                <h1 style="margin: 0; font-size: 28px;">📊 Monthly Parking Report</h1>
                <p style="margin: 10px 0 0 0; font-size: 18px;">{month_name}</p>
            </div>
            
            <p style="font-size: 18px;">Hi <strong>{user.full_name}</strong>,</p>
            <p>Here's your parking activity summary for {month_name}:</p>
            
            <!-- Summary Cards -->
            <div style="display: flex; flex-wrap: wrap; gap: 15px; margin: 30px 0;">
                <div style="flex: 1; min-width: 200px; background: #e8f5e8; padding: 20px; border-radius: 8px; text-align: center;">
                    <h3 style="margin: 0; color: #28a745; font-size: 32px;">{total_reservations}</h3>
                    <p style="margin: 5px 0 0 0; color: #666;">Total Reservations</p>
                </div>
                <div style="flex: 1; min-width: 200px; background: #e3f2fd; padding: 20px; border-radius: 8px; text-align: center;">
                    <h3 style="margin: 0; color: #007bff; font-size: 32px;">{completed_reservations}</h3>
                    <p style="margin: 5px 0 0 0; color: #666;">Completed</p>
                </div>
                <div style="flex: 1; min-width: 200px; background: #fff3e0; padding: 20px; border-radius: 8px; text-align: center;">
                    <h3 style="margin: 0; color: #ff9800; font-size: 32px;">₹{total_spent:.2f}</h3>
                    <p style="margin: 5px 0 0 0; color: #666;">Total Spent</p>
                </div>
                <div style="flex: 1; min-width: 200px; background: #f3e5f5; padding: 20px; border-radius: 8px; text-align: center;">
                    <h3 style="margin: 0; color: #9c27b0; font-size: 32px;">{total_hours:.1f}h</h3>
                    <p style="margin: 5px 0 0 0; color: #666;">Total Hours</p>
                </div>
            </div>
            
            <!-- Key Insights -->
            <div style="background-color: #f8f9fa; padding: 25px; border-radius: 8px; margin: 30px 0;">
                <h3 style="color: #2c3e50; margin-top: 0;">🔍 Key Insights</h3>
                <ul style="list-style: none; padding: 0;">
                    <li style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #007bff;">
                        <strong>Completion Rate:</strong> {completion_rate:.1f}% of your reservations were completed
                    </li>
                    <li style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #28a745;">
                        <strong>Average Cost per Hour:</strong> ₹{average_cost_per_hour:.2f}
                    </li>
                    {f'<li style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #17a2b8;"><strong>Most Used Lot:</strong> {most_used_lot} ({most_used_lot_count} times)</li>' if most_used_lot else ''}
                    {f'<li style="margin: 10px 0; padding: 10px; background: white; border-radius: 5px; border-left: 4px solid #ffc107;"><strong>Peak Usage Time:</strong> {peak_hour}</li>' if peak_hour else ''}
                </ul>
            </div>
            
            <!-- Recent Reservations -->
            <div style="margin: 30px 0;">
                <h3 style="color: #2c3e50;">📋 Recent Reservations</h3>
                <table style="width: 100%; border-collapse: collapse; background: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                    <thead style="background-color: #007bff; color: white;">
                        <tr>
                            <th style="padding: 12px; text-align: left;">ID</th>
                            <th style="padding: 12px; text-align: left;">Parking Lot</th>
                            <th style="padding: 12px; text-align: left;">Date</th>
                            <th style="padding: 12px; text-align: left;">Status</th>
                            <th style="padding: 12px; text-align: left;">Cost</th>
                        </tr>
                    </thead>
                    <tbody>
                        {reservations_table}
                    </tbody>
                </table>
            </div>
            
            <!-- Call to Action -->
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 25px; border-radius: 8px; text-align: center; margin: 30px 0;">
                <h3 style="margin: 0 0 15px 0;">Ready for More Parking?</h3>
                <p style="margin: 0 0 20px 0;">Book your next parking spot and enjoy hassle-free parking!</p>
                <a href="#" style="display: inline-block; padding: 12px 30px; background-color: white; color: #667eea; text-decoration: none; border-radius: 25px; font-weight: bold;">Book Now</a>
            </div>
            
            <p style="color: #666; font-size: 14px; text-align: center; margin-top: 40px;">
                This report was generated automatically on {datetime.utcnow().strftime('%d/%m/%Y at %H:%M UTC')}<br>
                Best regards,<br>
                <strong>Vehicle Parking App Team</strong>
            </p>
        </div>
    </body>
    </html>
    """
    
    return html_content

@celery_app.task
def generate_user_csv_export(user_id):
    """Generate CSV export for user's parking history"""
    try:
        app = Flask(__name__)
        app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///parking_app.db')
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        
        db.init_app(app)
        
        with app.app_context():
            user = User.query.get(user_id)
            if not user:
                return "User not found"
            
            # Get all user reservations
            reservations = Reservation.query.filter_by(user_id=user_id).order_by(
                Reservation.created_at.desc()
            ).all()
            
            # Create temporary file
            temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
            
            # Write CSV data
            writer = csv.writer(temp_file)
            
            # Header
            writer.writerow([
                'Reservation ID',
                'Parking Lot',
                'Spot Number',
                'Reserved At',
                'Check In Time',
                'Check Out Time',
                'Duration (Hours)',
                'Hourly Rate',
                'Total Cost',
                'Status',
                'Vehicle Number',
                'Notes'
            ])
            
            # Data rows
            for reservation in reservations:
                writer.writerow([
                    reservation.reservation_id,
                    reservation.lot.name if reservation.lot else 'N/A',
                    reservation.spot.spot_number if reservation.spot else 'N/A',
                    reservation.reserved_at.strftime('%Y-%m-%d %H:%M:%S') if reservation.reserved_at else '',
                    reservation.parking_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.parking_timestamp else '',
                    reservation.leaving_timestamp.strftime('%Y-%m-%d %H:%M:%S') if reservation.leaving_timestamp else '',
                    f"{reservation.get_duration_hours():.2f}" if reservation.get_duration_hours() else '',
                    f"₹{reservation.hourly_rate:.2f}",
                    f"₹{reservation.parking_cost:.2f}" if reservation.parking_cost else '₹0.00',
                    reservation.status.title(),
                    reservation.vehicle_number or '',
                    reservation.notes or ''
                ])
            
            temp_file.close()
            
            # Send email with CSV attachment
            email_sent = send_email(
                to_email=user.email,
                subject="📄 Your Parking History Export",
                html_content=f"""
                <p>Hi {user.full_name},</p>
                <p>Your parking history export is attached to this email.</p>
                <p>The export contains {len(reservations)} reservations.</p>
                <p>Best regards,<br>Vehicle Parking App Team</p>
                """,
                attachments=[{
                    'file_path': temp_file.name,
                    'filename': f'parking_history_{user.username}_{datetime.utcnow().strftime("%Y%m%d")}.csv'
                }]
            )
            
            # Clean up temporary file
            os.unlink(temp_file.name)
            
            if email_sent:
                return f"CSV export sent successfully to {user.email}"
            else:
                return "Failed to send CSV export email"
    
    except Exception as e:
        return f"Failed to generate CSV export: {str(e)}"
