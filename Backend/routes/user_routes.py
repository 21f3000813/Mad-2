from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.db import db, redis_client
from models.user import User
from models.lot import ParkingLot
from models.spot import ParkingSpot
from models.reservation import Reservation
from datetime import datetime, timedelta
import json

user_bp = Blueprint('user', __name__)

def get_current_user():
    """Get current user from JWT token"""
    current_user_id = get_jwt_identity()
    return User.query.filter_by(public_id=current_user_id).first()

@user_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def user_dashboard():
    """Get user dashboard data"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get user's reservations
        active_reservations = user.get_active_reservations()
        recent_reservations = user.get_reservation_history(limit=10)
        
        # Calculate user statistics
        total_reservations = len(user.reservations)
        completed_reservations = len([r for r in user.reservations if r.status == 'completed'])
        total_spent = sum([r.parking_cost for r in user.reservations if r.parking_cost])
        
        # Get favorite lots (most used)
        lot_usage = {}
        for reservation in user.reservations:
            lot_id = reservation.lot_id
            if lot_id in lot_usage:
                lot_usage[lot_id] += 1
            else:
                lot_usage[lot_id] = 1
        
        favorite_lots = []
        if lot_usage:
            sorted_lots = sorted(lot_usage.items(), key=lambda x: x[1], reverse=True)
            for lot_id, usage_count in sorted_lots[:3]:
                lot = ParkingLot.query.get(lot_id)
                if lot:
                    lot_data = lot.to_dict()
                    lot_data['usage_count'] = usage_count
                    favorite_lots.append(lot_data)
        
        dashboard_data = {
            'user_info': user.to_dict(include_sensitive=True),
            'statistics': {
                'total_reservations': total_reservations,
                'active_reservations': len(active_reservations),
                'completed_reservations': completed_reservations,
                'total_spent': total_spent
            },
            'active_reservations': [res.to_dict(include_related=True) for res in active_reservations],
            'recent_reservations': [res.to_dict(include_related=True) for res in recent_reservations],
            'favorite_lots': favorite_lots
        }
        
        return jsonify({
            'success': True,
            'message': 'Dashboard data retrieved successfully',
            'data': dashboard_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get dashboard data',
            'error': str(e)
        }), 500

@user_bp.route('/lots', methods=['GET'])
@jwt_required()
def get_available_lots():
    """Get available parking lots"""
    try:
        # Check cache first
        cache_key = 'available_lots'
        cached_data = redis_client.get(cache_key)
        
        if cached_data:
            lots_data = json.loads(cached_data)
        else:
            lots = ParkingLot.query.filter_by(is_active=True).all()
            lots_data = []
            
            for lot in lots:
                lot_data = lot.to_dict()
                # Add real-time availability
                lot_data['has_available_spots'] = lot.get_available_spots_count() > 0
                lots_data.append(lot_data)
            
            # Cache for 2 minutes
            redis_client.setex(cache_key, 120, json.dumps(lots_data, default=str))
        
        return jsonify({
            'success': True,
            'message': 'Available lots retrieved successfully',
            'data': lots_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get available lots',
            'error': str(e)
        }), 500

@user_bp.route('/lots/<int:lot_id>', methods=['GET'])
@jwt_required()
def get_lot_details(lot_id):
    """Get detailed information about a specific lot"""
    try:
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return jsonify({
                'success': False,
                'message': 'Parking lot not found'
            }), 404
        
        lot_data = lot.to_dict(include_spots=True)
        
        # Add additional details
        lot_data['reviews'] = []  # Placeholder for future reviews feature
        lot_data['amenities'] = []  # Placeholder for future amenities feature
        
        return jsonify({
            'success': True,
            'message': 'Lot details retrieved successfully',
            'data': lot_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get lot details',
            'error': str(e)
        }), 500

@user_bp.route('/reservations', methods=['POST'])
@jwt_required()
def create_reservation():
    """Create a new parking reservation"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        data = request.get_json()
        
        # Validate required fields
        if not data.get('lot_id'):
            return jsonify({
                'success': False,
                'message': 'Lot ID is required'
            }), 400
        
        lot_id = int(data['lot_id'])
        lot = ParkingLot.query.get(lot_id)
        
        if not lot:
            return jsonify({
                'success': False,
                'message': 'Parking lot not found'
            }), 404
        
        if not lot.is_active:
            return jsonify({
                'success': False,
                'message': 'Parking lot is not active'
            }), 400
        
        # Check if user has any active reservations
        active_reservations = Reservation.query.filter_by(
            user_id=user.id,
            status='active'
        ).count()
        
        if active_reservations > 0:
            return jsonify({
                'success': False,
                'message': 'You already have an active reservation'
            }), 400
        
        # Find available spot in the lot
        available_spot = ParkingSpot.query.filter_by(
            lot_id=lot.id,
            status='A'  # Available
        ).first()
        
        if not available_spot:
            return jsonify({
                'success': False,
                'message': 'No available spots in this lot'
            }), 400
        
        # Parse datetime if provided
        start_time = None
        end_time = None
        if data.get('start_time') and data.get('end_time'):
            try:
                from datetime import datetime
                start_time = datetime.fromisoformat(data['start_time'].replace('Z', '+00:00'))
                end_time = datetime.fromisoformat(data['end_time'].replace('Z', '+00:00'))
            except ValueError:
                pass
        
        # Create reservation
        new_reservation = Reservation(
            user_id=user.id,
            spot_id=available_spot.id,
            lot_id=lot.id,
            hourly_rate=lot.price_per_hour,
            parking_cost=float(data.get('total_cost', 0)),
            vehicle_number=data.get('vehicle_number'),
            notes=data.get('notes'),
            payment_status='pending'
        )
        
        # Set parking timestamps if provided
        if start_time and end_time:
            new_reservation.parking_timestamp = start_time
            new_reservation.leaving_timestamp = end_time
        
        db.session.add(new_reservation)
        
        # Note: Spot remains available until check-in
        # Only mark as occupied when user actually checks in
        
        db.session.commit()
        
        # Clear cache
        redis_client.delete('available_lots')
        
        return jsonify({
            'success': True,
            'message': 'Reservation created successfully',
            'data': new_reservation.to_dict(include_related=True)
        }), 201
        
    except Exception as e:
        print(f"ERROR creating reservation: {str(e)}")
        print(f"ERROR type: {type(e)}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to create reservation',
            'error': str(e)
        }), 500

@user_bp.route('/reservations/<int:reservation_id>/checkin', methods=['POST'])
@jwt_required()
def checkin_reservation(reservation_id):
    """Check in to a reservation"""
    try:
        print(f"DEBUG: Check-in request for reservation ID: {reservation_id}")
        
        user = get_current_user()
        if not user:
            print(f"DEBUG: User not found for check-in")
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        print(f"DEBUG: User found: {user.id}")
        
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            user_id=user.id
        ).first()
        
        if not reservation:
            print(f"DEBUG: Reservation not found for ID: {reservation_id}, User: {user.id}")
            return jsonify({
                'success': False,
                'message': 'Reservation not found'
            }), 404
        
        print(f"DEBUG: Reservation found: {reservation.id}, Status: {reservation.status}")
        print(f"DEBUG: Reservation spot: {reservation.spot_id}")
        
        data = request.get_json() or {}
        vehicle_number = data.get('vehicle_number', reservation.vehicle_number)
        
        print(f"DEBUG: About to call check_in with vehicle: {vehicle_number}")
        success, message = reservation.check_in(vehicle_number)
        print(f"DEBUG: check_in result: success={success}, message={message}")
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        # Clear cache
        redis_client.delete('available_lots')
        
        return jsonify({
            'success': True,
            'message': message,
            'data': reservation.to_dict(include_related=True)
        }), 200
        
    except Exception as e:
        print(f"ERROR in checkin_reservation: {str(e)}")
        print(f"ERROR type: {type(e)}")
        import traceback
        traceback.print_exc()
        return jsonify({
            'success': False,
            'message': 'Failed to check in',
            'error': str(e)
        }), 500

@user_bp.route('/reservations/<int:reservation_id>/checkout', methods=['POST'])
@jwt_required()
def checkout_reservation(reservation_id):
    """Check out from a reservation"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            user_id=user.id
        ).first()
        
        if not reservation:
            return jsonify({
                'success': False,
                'message': 'Reservation not found'
            }), 404
        
        success, message = reservation.check_out()
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        # Clear cache
        redis_client.delete('available_lots')
        
        return jsonify({
            'success': True,
            'message': message,
            'data': reservation.to_dict(include_related=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to check out',
            'error': str(e)
        }), 500

@user_bp.route('/reservations/<int:reservation_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_reservation(reservation_id):
    """Cancel a reservation"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            user_id=user.id
        ).first()
        
        if not reservation:
            return jsonify({
                'success': False,
                'message': 'Reservation not found'
            }), 404
        
        success, message = reservation.cancel()
        
        if not success:
            return jsonify({
                'success': False,
                'message': message
            }), 400
        
        # Clear cache
        redis_client.delete('available_lots')
        
        return jsonify({
            'success': True,
            'message': message,
            'data': reservation.to_dict(include_related=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to cancel reservation',
            'error': str(e)
        }), 500

@user_bp.route('/reservations', methods=['GET'])
@jwt_required()
def get_user_reservations():
    """Get user's reservations with filters"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 10))
        status = request.args.get('status')
        
        query = Reservation.query.filter_by(user_id=user.id)
        
        if status:
            query = query.filter_by(status=status)
        
        reservations = query.order_by(Reservation.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'success': True,
            'message': 'Reservations retrieved successfully',
            'data': {
                'reservations': [res.to_dict(include_related=True) for res in reservations.items],
                'pagination': {
                    'page': page,
                    'per_page': per_page,
                    'total': reservations.total,
                    'pages': reservations.pages,
                    'has_next': reservations.has_next,
                    'has_prev': reservations.has_prev
                }
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get reservations',
            'error': str(e)
        }), 500

@user_bp.route('/reservations/<int:reservation_id>/extend', methods=['POST'])
@jwt_required()
def extend_reservation(reservation_id):
    """Extend reservation expiry time"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        reservation = Reservation.query.filter_by(
            id=reservation_id,
            user_id=user.id
        ).first()
        
        if not reservation:
            return jsonify({
                'success': False,
                'message': 'Reservation not found'
            }), 404
        
        data = request.get_json() or {}
        minutes = int(data.get('minutes', 30))
        
        success = reservation.extend_reservation(minutes)
        
        if not success:
            return jsonify({
                'success': False,
                'message': 'Cannot extend this reservation'
            }), 400
        
        return jsonify({
            'success': True,
            'message': f'Reservation extended by {minutes} minutes',
            'data': reservation.to_dict(include_related=True)
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to extend reservation',
            'error': str(e)
        }), 500

@user_bp.route('/history', methods=['GET'])
@jwt_required()
def get_user_history():
    """Get user's parking history with statistics"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Date range filter
        days = int(request.args.get('days', 30))
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get reservations in date range
        reservations = Reservation.query.filter(
            Reservation.user_id == user.id,
            Reservation.created_at >= start_date
        ).order_by(Reservation.created_at.desc()).all()
        
        # Calculate statistics
        total_reservations = len(reservations)
        completed_reservations = len([r for r in reservations if r.status == 'completed'])
        total_spent = sum([r.parking_cost for r in reservations if r.parking_cost])
        total_hours = sum([r.get_duration_hours() for r in reservations if r.get_duration_hours()])
        
        # Most used lots
        lot_usage = {}
        for reservation in reservations:
            lot_name = reservation.lot.name if reservation.lot else 'Unknown'
            if lot_name in lot_usage:
                lot_usage[lot_name] += 1
            else:
                lot_usage[lot_name] = 1
        
        most_used_lots = sorted(lot_usage.items(), key=lambda x: x[1], reverse=True)[:5]
        
        history_data = {
            'period': f'Last {days} days',
            'statistics': {
                'total_reservations': total_reservations,
                'completed_reservations': completed_reservations,
                'cancelled_reservations': len([r for r in reservations if r.status == 'cancelled']),
                'total_spent': total_spent,
                'total_hours': total_hours,
                'average_cost_per_hour': total_spent / total_hours if total_hours > 0 else 0
            },
            'most_used_lots': [
                {'lot_name': lot_name, 'usage_count': count}
                for lot_name, count in most_used_lots
            ],
            'reservations': [res.to_dict(include_related=True) for res in reservations[:20]]  # Limit to recent 20
        }
        
        return jsonify({
            'success': True,
            'message': 'History retrieved successfully',
            'data': history_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get history',
            'error': str(e)
        }), 500

@user_bp.route('/stats', methods=['GET'])
@jwt_required()
def get_user_stats():
    """Get user dashboard statistics"""
    try:
        user = get_current_user()
        if not user:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
        
        # Get user's reservations statistics
        total_reservations = Reservation.query.filter_by(user_id=user.id).count()
        active_reservations = Reservation.query.filter_by(
            user_id=user.id,
            status='active'
        ).count()
        completed_reservations = Reservation.query.filter_by(
            user_id=user.id,
            status='completed'
        ).count()
        
        # Calculate total spent
        total_spent = db.session.query(
            db.func.sum(Reservation.parking_cost)
        ).filter_by(
            user_id=user.id,
            status='completed'
        ).scalar() or 0
        
        # Get recent reservations
        recent_reservations = Reservation.query.filter_by(
            user_id=user.id
        ).order_by(Reservation.created_at.desc()).limit(5).all()
        
        stats = {
            'totalReservations': total_reservations,
            'activeReservations': active_reservations,
            'completedReservations': completed_reservations,
            'totalSpent': float(total_spent),
            'recentReservations': [
                {
                    'id': res.id,
                    'reservation_id': res.reservation_id,
                    'status': res.status,
                    'created_at': res.created_at.isoformat() if res.created_at else None,
                    'parking_cost': float(res.parking_cost) if res.parking_cost else 0
                } for res in recent_reservations
            ]
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get user stats',
            'error': str(e)
        }), 500

@user_bp.route('/search', methods=['POST'])
@jwt_required()
def search_parking_spots():
    """Search for available parking spots based on criteria"""
    try:
        data = request.get_json()
        
        # Get search parameters
        location = data.get('location', '').strip()
        date = data.get('date')
        start_time = data.get('startTime')
        end_time = data.get('endTime')
        
        if not all([date, start_time, end_time]):
            return jsonify({
                'success': False,
                'message': 'Date, start time, and end time are required'
            }), 400
        
        # Parse datetime strings
        try:
            from datetime import datetime, timedelta
            search_date = datetime.strptime(date, '%Y-%m-%d').date()
            start_datetime = datetime.strptime(f"{date} {start_time}", '%Y-%m-%d %H:%M')
            end_datetime = datetime.strptime(f"{date} {end_time}", '%Y-%m-%d %H:%M')
        except ValueError:
            return jsonify({
                'success': False,
                'message': 'Invalid date or time format'
            }), 400
        
        # Validate time range
        if start_datetime >= end_datetime:
            return jsonify({
                'success': False,
                'message': 'End time must be after start time'
            }), 400
        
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
        
        lots = query.all()
        
        if not lots:
            return jsonify({
                'success': True,
                'message': 'No parking lots found for the given criteria',
                'data': []
            }), 200
        
        search_results = []
        
        for lot in lots:
            # Get available spots for this lot
            available_spots = ParkingSpot.query.filter_by(
                lot_id=lot.id,
                status='A'  # 'A' = Available
            ).count()
            
            # For now, we'll skip the complex reservation checking since the model
            # is designed for a different workflow. All available spots are truly available.
            truly_available = available_spots
            
            if truly_available > 0:
                # Calculate total cost
                duration_hours = (end_datetime - start_datetime).total_seconds() / 3600
                total_cost = duration_hours * lot.price_per_hour
                
                search_results.append({
                    'id': lot.id,
                    'name': lot.name,
                    'prime_location_name': lot.prime_location_name,
                    'address': lot.address,
                    'price_per_hour': lot.price_per_hour,
                    'available_spots': truly_available,
                    'total_spots': lot.number_of_spots,
                    'duration_hours': round(duration_hours, 2),
                    'total_cost': round(total_cost, 2),
                    'description': lot.description,
                    'distance': 0  # Can be calculated with coordinates later
                })
        
        # Sort by availability and price
        search_results.sort(key=lambda x: (-x['available_spots'], x['price_per_hour']))
        
        return jsonify({
            'success': True,
            'message': f'Found {len(search_results)} available parking options',
            'data': search_results
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to search parking spots',
            'error': str(e)
        }), 500
