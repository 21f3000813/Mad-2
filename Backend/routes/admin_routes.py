from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from models.db import db, redis_client
from models.user import User
from models.lot import ParkingLot
from models.spot import ParkingSpot
from models.reservation import Reservation
from datetime import datetime, timedelta
import json

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/auth-test', methods=['GET'])
@jwt_required()
def auth_test():
    """Test endpoint to check authentication"""
    try:
        current_user_id = get_jwt_identity()
        user = User.query.filter_by(public_id=current_user_id).first()
        
        return jsonify({
            'success': True,
            'jwt_identity': current_user_id,
            'user_found': user is not None,
            'user_email': user.email if user else None,
            'user_role': user.role if user else None,
            'is_admin': user.is_admin() if user else False
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def admin_required(f):
    """Decorator to ensure user is admin"""
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.filter_by(public_id=current_user_id).first()
        
        if not user or user.role != 'admin':
            return jsonify({
                'success': False,
                'message': 'Admin access required'
            }), 403
        
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
@admin_required
def admin_dashboard():
    """Get admin dashboard data"""
    try:
        # Check cache first
        cache_key = 'admin_dashboard_stats'
        cached_data = redis_client.get(cache_key)
        
        if cached_data:
            return jsonify({
                'success': True,
                'message': 'Dashboard data retrieved successfully',
                'data': json.loads(cached_data),
                'cached': True
            }), 200
        
        # Calculate statistics
        total_users = User.query.filter_by(role='user').count()
        total_lots = ParkingLot.query.count()
        total_spots = ParkingSpot.query.count()
        available_spots = ParkingSpot.query.filter_by(status='A').count()
        occupied_spots = ParkingSpot.query.filter_by(status='O').count()
        
        # Reservation statistics
        active_reservations = Reservation.query.filter_by(status='active').count()
        total_reservations = Reservation.query.count()
        today_reservations = Reservation.query.filter(
            Reservation.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        ).count()
        
        # Revenue statistics
        total_revenue = db.session.query(db.func.sum(Reservation.parking_cost)).filter(
            Reservation.status == 'completed'
        ).scalar() or 0
        
        today_revenue = db.session.query(db.func.sum(Reservation.parking_cost)).filter(
            Reservation.status == 'completed',
            Reservation.leaving_timestamp >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        ).scalar() or 0
        
        # Recent activities
        recent_reservations = Reservation.query.order_by(
            Reservation.created_at.desc()
        ).limit(10).all()
        
        # Top performing lots
        lot_stats = []
        for lot in ParkingLot.query.all():
            lot_revenue = db.session.query(db.func.sum(Reservation.parking_cost)).filter(
                Reservation.lot_id == lot.id,
                Reservation.status == 'completed'
            ).scalar() or 0
            
            lot_stats.append({
                'lot': lot.to_dict(),
                'total_revenue': lot_revenue,
                'utilization_rate': lot.get_utilization_rate()
            })
        
        # Sort by revenue
        lot_stats.sort(key=lambda x: x['total_revenue'], reverse=True)
        
        dashboard_data = {
            'overview': {
                'total_users': total_users,
                'total_lots': total_lots,
                'total_spots': total_spots,
                'available_spots': available_spots,
                'occupied_spots': occupied_spots,
                'utilization_rate': round((occupied_spots / total_spots * 100), 2) if total_spots > 0 else 0
            },
            'reservations': {
                'active_reservations': active_reservations,
                'total_reservations': total_reservations,
                'today_reservations': today_reservations
            },
            'revenue': {
                'total_revenue': total_revenue,
                'today_revenue': today_revenue
            },
            'recent_activities': [res.to_dict(include_related=True) for res in recent_reservations],
            'top_lots': lot_stats[:5],
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Cache for 5 minutes
        redis_client.setex(cache_key, 300, json.dumps(dashboard_data, default=str))
        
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

@admin_bp.route('/stats', methods=['GET'])
@jwt_required()
@admin_required
def admin_stats():
    """Get admin statistics - simplified version of dashboard"""
    try:
        # Check cache first
        cache_key = 'admin_dashboard_stats'
        cached_data = redis_client.get(cache_key)
        
        if cached_data:
            dashboard_data = json.loads(cached_data)
            # Extract just the overview stats for the stats endpoint
            stats = {
                'totalSpots': dashboard_data['overview']['total_spots'],
                'availableSpots': dashboard_data['overview']['available_spots'],
                'occupiedSpots': dashboard_data['overview']['occupied_spots'],
                'totalLots': dashboard_data['overview']['total_lots'],
                'totalUsers': dashboard_data['overview']['total_users'],
                'totalReservations': dashboard_data['reservations']['total_reservations'],
                'revenue': dashboard_data['revenue']['total_revenue']
            }
            return jsonify(stats), 200
        
        # Calculate statistics if not cached
        total_users = User.query.filter_by(role='user').count()
        total_lots = ParkingLot.query.count()
        total_spots = ParkingSpot.query.count()
        available_spots = ParkingSpot.query.filter_by(status='A').count()  # 'A' = Available
        occupied_spots = ParkingSpot.query.filter_by(status='O').count()   # 'O' = Occupied
        total_reservations = Reservation.query.count()
        
        # Calculate total revenue
        total_revenue = db.session.query(db.func.sum(Reservation.total_cost)).scalar() or 0
        
        stats = {
            'totalSpots': total_spots,
            'availableSpots': available_spots,
            'occupiedSpots': occupied_spots,
            'totalLots': total_lots,
            'totalUsers': total_users,
            'totalReservations': total_reservations,
            'revenue': float(total_revenue)
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        # Return default stats if there's an error
        return jsonify({
            'totalSpots': 0,
            'availableSpots': 0,
            'occupiedSpots': 0,
            'totalLots': 0,
            'totalUsers': 0,
            'totalReservations': 0,
            'revenue': 0
        }), 200

@admin_bp.route('/lots', methods=['GET'])
@jwt_required()
@admin_required
def get_all_lots():
    """Get all parking lots"""
    try:
        lots = ParkingLot.query.all()
        lots_data = [lot.to_dict(include_spots=True) for lot in lots]
        
        return jsonify({
            'success': True,
            'message': 'Parking lots retrieved successfully',
            'data': lots_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get parking lots',
            'error': str(e)
        }), 500

@admin_bp.route('/lots', methods=['POST'])
@jwt_required()
@admin_required
def create_lot():
    """Create new parking lot"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'prime_location_name', 'address', 'pin_code', 'price_per_hour', 'number_of_spots']
        missing_fields = [field for field in required_fields if not data.get(field)]
        
        if missing_fields:
            return jsonify({
                'success': False,
                'message': f'Missing required fields: {", ".join(missing_fields)}'
            }), 400
        
        # Validate number of spots
        if not isinstance(data['number_of_spots'], int) or data['number_of_spots'] <= 0:
            return jsonify({
                'success': False,
                'message': 'Number of spots must be a positive integer'
            }), 400
        
        # Validate price
        if not (isinstance(data['price_per_hour'], (int, float))) or data['price_per_hour'] <= 0:
            return jsonify({
                'success': False,
                'message': 'Price per hour must be a positive number'
            }), 400
        
        # Check if lot name already exists
        existing_lot = ParkingLot.query.filter_by(name=data['name']).first()
        if existing_lot:
            return jsonify({
                'success': False,
                'message': 'Parking lot with this name already exists'
            }), 409
        
        # Create new lot
        new_lot = ParkingLot(
            name=data['name'],
            prime_location_name=data['prime_location_name'],
            address=data['address'],
            pin_code=data['pin_code'],
            price_per_hour=float(data['price_per_hour']),
            number_of_spots=int(data['number_of_spots']),
            description=data.get('description', ''),
            latitude=data.get('latitude'),
            longitude=data.get('longitude')
        )
        
        db.session.add(new_lot)
        db.session.commit()
        
        # Create parking spots
        new_lot.create_parking_spots()
        
        # Clear cache
        redis_client.delete('admin_dashboard_stats')
        
        return jsonify({
            'success': True,
            'message': 'Parking lot created successfully',
            'data': new_lot.to_dict(include_spots=True)
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to create parking lot',
            'error': str(e)
        }), 500

@admin_bp.route('/lots/<int:lot_id>', methods=['PUT'])
@jwt_required()
@admin_required
def update_lot(lot_id):
    """Update parking lot"""
    try:
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return jsonify({
                'success': False,
                'message': 'Parking lot not found'
            }), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            # Check if new name conflicts with existing lots
            existing_lot = ParkingLot.query.filter(
                ParkingLot.name == data['name'],
                ParkingLot.id != lot_id
            ).first()
            if existing_lot:
                return jsonify({
                    'success': False,
                    'message': 'Parking lot with this name already exists'
                }), 409
            lot.name = data['name']
        
        if 'prime_location_name' in data:
            lot.prime_location_name = data['prime_location_name']
        if 'address' in data:
            lot.address = data['address']
        if 'pin_code' in data:
            lot.pin_code = data['pin_code']
        if 'price_per_hour' in data:
            if data['price_per_hour'] <= 0:
                return jsonify({
                    'success': False,
                    'message': 'Price per hour must be positive'
                }), 400
            lot.price_per_hour = float(data['price_per_hour'])
        if 'description' in data:
            lot.description = data['description']
        if 'latitude' in data:
            lot.latitude = data['latitude']
        if 'longitude' in data:
            lot.longitude = data['longitude']
        if 'is_active' in data:
            lot.is_active = data['is_active']
        
        # Handle number of spots update
        if 'number_of_spots' in data:
            new_count = int(data['number_of_spots'])
            if new_count <= 0:
                return jsonify({
                    'success': False,
                    'message': 'Number of spots must be positive'
                }), 400
            
            success, message = lot.update_spot_count(new_count)
            if not success:
                return jsonify({
                    'success': False,
                    'message': message
                }), 400
        
        db.session.commit()
        
        # Clear cache
        redis_client.delete('admin_dashboard_stats')
        
        return jsonify({
            'success': True,
            'message': 'Parking lot updated successfully',
            'data': lot.to_dict(include_spots=True)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to update parking lot',
            'error': str(e)
        }), 500

@admin_bp.route('/lots/<int:lot_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def delete_lot(lot_id):
    """Delete parking lot - simple implementation"""
    try:
        lot = ParkingLot.query.get(lot_id)
        if not lot:
            return jsonify({
                'success': False,
                'message': 'Parking lot not found'
            }), 404
        
        # Simple delete - just remove from database
        db.session.delete(lot)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Parking lot deleted successfully'
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': 'Failed to delete parking lot',
            'error': str(e)
        }), 500

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def get_all_users():
    """Get all users"""
    try:
        users = User.query.filter_by(role='user').all()
        users_data = []
        
        for user in users:
            user_data = user.to_dict(include_sensitive=True)
            user_data['active_reservations_count'] = len(user.get_active_reservations())
            user_data['total_reservations_count'] = len(user.reservations)
            users_data.append(user_data)
        
        return jsonify({
            'success': True,
            'message': 'Users retrieved successfully',
            'data': users_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get users',
            'error': str(e)
        }), 500

@admin_bp.route('/reservations', methods=['GET'])
@jwt_required()
@admin_required
def get_all_reservations():
    """Get all reservations with filters"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')
        lot_id = request.args.get('lot_id')
        
        query = Reservation.query
        
        if status:
            query = query.filter_by(status=status)
        if lot_id:
            query = query.filter_by(lot_id=int(lot_id))
        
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

@admin_bp.route('/analytics', methods=['GET'])
@jwt_required()
@admin_required
def get_analytics():
    """Get advanced analytics data"""
    try:
        # Date range (last 30 days by default)
        days = int(request.args.get('days', 30))
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Daily reservation counts
        daily_reservations = db.session.query(
            db.func.date(Reservation.created_at).label('date'),
            db.func.count(Reservation.id).label('count')
        ).filter(
            Reservation.created_at >= start_date
        ).group_by(
            db.func.date(Reservation.created_at)
        ).all()
        
        # Daily revenue
        daily_revenue = db.session.query(
            db.func.date(Reservation.leaving_timestamp).label('date'),
            db.func.sum(Reservation.parking_cost).label('revenue')
        ).filter(
            Reservation.leaving_timestamp >= start_date,
            Reservation.status == 'completed'
        ).group_by(
            db.func.date(Reservation.leaving_timestamp)
        ).all()
        
        # Lot utilization
        lot_utilization = []
        for lot in ParkingLot.query.all():
            total_reservations = Reservation.query.filter_by(lot_id=lot.id).count()
            completed_reservations = Reservation.query.filter_by(
                lot_id=lot.id, status='completed'
            ).count()
            
            lot_utilization.append({
                'lot_name': lot.name,
                'total_spots': lot.number_of_spots,
                'available_spots': lot.get_available_spots_count(),
                'occupied_spots': lot.get_occupied_spots_count(),
                'utilization_rate': lot.get_utilization_rate(),
                'total_reservations': total_reservations,
                'completed_reservations': completed_reservations
            })
        
        # User activity
        user_stats = db.session.query(
            User.id,
            User.username,
            User.full_name,
            db.func.count(Reservation.id).label('total_reservations'),
            db.func.sum(Reservation.parking_cost).label('total_spent')
        ).join(Reservation).group_by(User.id).order_by(
            db.func.count(Reservation.id).desc()
        ).limit(10).all()
        
        analytics_data = {
            'daily_reservations': [
                {'date': str(item.date), 'count': item.count}
                for item in daily_reservations
            ],
            'daily_revenue': [
                {'date': str(item.date), 'revenue': float(item.revenue or 0)}
                for item in daily_revenue
            ],
            'lot_utilization': lot_utilization,
            'top_users': [
                {
                    'user_id': user.id,
                    'username': user.username,
                    'full_name': user.full_name,
                    'total_reservations': user.total_reservations,
                    'total_spent': float(user.total_spent or 0)
                }
                for user in user_stats
            ],
            'period': f'Last {days} days'
        }
        
        return jsonify({
            'success': True,
            'message': 'Analytics data retrieved successfully',
            'data': analytics_data
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': 'Failed to get analytics data',
            'error': str(e)
        }), 500
