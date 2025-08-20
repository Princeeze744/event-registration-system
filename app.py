from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import db, Registrant, EventAnalytics, Payment
from email_service import send_confirmation_email, send_internal_notification, send_reminder_email, send_payment_confirmation
from config import Config
from datetime import datetime, timedelta
import json
from sqlalchemy import func, text
from sqlalchemy.exc import IntegrityError
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions
    db.init_app(app)
    from email_service import mail
    mail.init_app(app)
    
    return app

app = create_app()

# Helper functions
def calculate_event_stats():
    """Calculate comprehensive event statistics"""
    total_registrations = Registrant.query.count()
    paid_registrations = Registrant.query.filter_by(paid=True).count()
    revenue = db.session.query(func.sum(Registrant.total_cost)).filter_by(paid=True).scalar() or 0
    checkins = Registrant.query.filter_by(checkin_status=True).count()
    
    # Registration trend (last 7 days)
    seven_days_ago = datetime.utcnow() - timedelta(days=7)
    recent_registrations = Registrant.query.filter(
        Registrant.registration_date >= seven_days_ago
    ).count()
    
    return {
        'total_registrations': total_registrations,
        'paid_registrations': paid_registrations,
        'unpaid_registrations': total_registrations - paid_registrations,
        'revenue': float(revenue),
        'checkins': checkins,
        'recent_registrations': recent_registrations,
        'attendance_rate': (checkins / paid_registrations * 100) if paid_registrations > 0 else 0
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    try:
        print("Registration form submitted")
        data = request.form
        print(f"Form data: {data}")
        
        # Check if email already exists
        existing_registrant = Registrant.query.filter_by(email=data.get('email')).first()
        if existing_registrant:
            return render_template('error.html', 
                                 error="This email is already registered. Please use a different email address or contact support if you need to make changes to your registration.")
        
        # Calculate total cost
        ticket_type = data.get('ticket_type')
        quantity = int(data.get('quantity', 1))
        total_cost = app.config['TICKET_PRICES'][ticket_type] * quantity
        
        # Create new registrant
        registrant = Registrant(
            first_name=data.get('first_name'),
            last_name=data.get('last_name'),
            email=data.get('email'),
            ticket_type=ticket_type,
            quantity=quantity,
            total_cost=total_cost,
            paid=False
        )
        
        db.session.add(registrant)
        db.session.commit()
        print(f"Registrant saved with ID: {registrant.id}")
        
        # Convert to dict for email functions
        registrant_dict = registrant.to_dict()
        
        # Try to send emails, but don't fail if they don't work
        try:
            # Send confirmation email
            send_confirmation_email(registrant_dict)
            print("Confirmation email sent")
        except Exception as e:
            print(f"Email error (confirmation): {str(e)}")
            # Continue even if email fails
        
        try:
            # Send internal notification
            send_internal_notification(registrant_dict)
            print("Internal notification sent")
        except Exception as e:
            print(f"Email error (internal): {str(e)}")
            # Continue even if email fails
        
        print("Redirecting to success page")
        # Redirect to success page with registration ID
        return redirect(url_for('registration_success', registration_id=registrant.id))
    
    except IntegrityError as e:
        db.session.rollback()  # Important: rollback the failed transaction
        print(f"Database integrity error: {str(e)}")
        return render_template('error.html', 
                             error="This email is already registered. Please use a different email address.")
    
    except Exception as e:
        print(f"Registration error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/success/<int:registration_id>')
def registration_success(registration_id):
    try:
        registrant = Registrant.query.get_or_404(registration_id)
        return render_template('success.html', registrant=registrant.to_dict())
    except Exception as e:
        print(f"Success page error: {str(e)}")
        return render_template('error.html', error=str(e))

@app.route('/payment/<int:registration_id>')
def payment_page(registration_id):
    registrant = Registrant.query.get_or_404(registration_id)
    return render_template('payment.html', registrant=registrant.to_dict())

@app.route('/process_payment/<int:registration_id>', methods=['POST'])
def process_payment(registration_id):
    try:
        registrant = Registrant.query.get_or_404(registration_id)
        data = request.form
        
        # Create payment record
        payment = Payment(
            registrant_id=registration_id,
            amount=registrant.total_cost,
            payment_method=data.get('payment_method', 'manual'),
            payment_status='completed',
            transaction_id=f"txn_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}",
            payment_date=datetime.utcnow()
        )
        
        db.session.add(payment)
        
        # Update registrant payment status
        registrant.paid = True
        db.session.commit()
        
        # Send payment confirmation email
        send_payment_confirmation(registrant.to_dict(), payment.to_dict())
        
        return jsonify({
            'success': True,
            'message': 'Payment processed successfully',
            'payment_id': payment.id
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Payment failed: {str(e)}'
        }), 400

@app.route('/admin')
def admin_dashboard():
    stats = calculate_event_stats()
    
    # Get all registrants
    all_registrants = Registrant.query.all()
    
    # Create filtered views
    paid_registrations = Registrant.query.filter_by(paid=True).all()
    unpaid_registrations = Registrant.query.filter_by(paid=False).all()
    vip_registrations = Registrant.query.filter_by(ticket_type='vip').all()
    general_registrations = Registrant.query.filter_by(ticket_type='general').all()
    premium_registrations = Registrant.query.filter_by(ticket_type='premium').all()
    checked_in = Registrant.query.filter_by(checkin_status=True).all()
    
    # Calculate revenue projections
    total_revenue = stats['revenue']
    projected_revenue = total_revenue + sum(r.total_cost for r in unpaid_registrations)
    
    # Registration trends (last 14 days)
    trend_data = get_registration_trends(14)
    
    return render_template('admin.html',
                         stats=stats,
                         all_registrants=all_registrants,
                         paid_registrations=paid_registrations,
                         unpaid_registrations=unpaid_registrations,
                         vip_registrations=vip_registrations,
                         general_registrations=general_registrations,
                         premium_registrations=premium_registrations,
                         checked_in_registrations=checked_in,
                         total_revenue=total_revenue,
                         projected_revenue=projected_revenue,
                         trend_data=json.dumps(trend_data))

@app.route('/admin/analytics')
def analytics_dashboard():
    stats = calculate_event_stats()
    trend_data = get_registration_trends(30)
    ticket_distribution = get_ticket_distribution()
    
    return render_template('analytics.html',
                         stats=stats,
                         trend_data=json.dumps(trend_data),
                         ticket_distribution=json.dumps(ticket_distribution))

@app.route('/admin/payments')
def payment_management():
    payments = Payment.query.all()
    pending_payments = Payment.query.filter_by(payment_status='pending').all()
    completed_payments = Payment.query.filter_by(payment_status='completed').all()
    
    total_revenue = db.session.query(db.func.sum(Payment.amount)).filter(
        Payment.payment_status == 'completed'
    ).scalar() or 0
    
    return render_template('payments.html',
                         payments=payments,
                         pending_payments=pending_payments,
                         completed_payments=completed_payments,
                         total_revenue=total_revenue)

@app.route('/api/checkin/<int:registrant_id>', methods=['POST'])
def checkin_registrant(registrant_id):
    registrant = Registrant.query.get_or_404(registrant_id)
    
    if not registrant.paid:
        return jsonify({'error': 'Registrant has not paid'}), 400
    
    registrant.checkin_status = True
    registrant.checkin_time = datetime.utcnow()
    db.session.commit()
    
    return jsonify({'message': 'Checked in successfully', 'registrant': registrant.to_dict()})

@app.route('/api/stats')
def api_stats():
    stats = calculate_event_stats()
    return jsonify(stats)

@app.route('/api/registrants')
def api_registrants():
    registrants = Registrant.query.all()
    return jsonify([r.to_dict() for r in registrants])

def get_registration_trends(days=14):
    """Get registration trends for the specified number of days"""
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    trends = []
    current_date = start_date
    
    while current_date <= end_date:
        next_date = current_date + timedelta(days=1)
        count = Registrant.query.filter(
            Registrant.registration_date >= current_date,
            Registrant.registration_date < next_date
        ).count()
        
        trends.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'registrations': count
        })
        
        current_date = next_date
    
    return trends

def get_ticket_distribution():
    """Get distribution of ticket types"""
    distribution = {}
    for ticket_type in ['general', 'vip', 'premium']:
        count = Registrant.query.filter_by(ticket_type=ticket_type).count()
        distribution[ticket_type] = count
    
    return distribution

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)