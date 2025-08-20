from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()

class Registrant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)
    ticket_type = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    total_cost = db.Column(db.Float, nullable=False)
    paid = db.Column(db.Boolean, default=False)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # These columns might not exist in the database yet
    # We'll handle them gracefully in the application code
    try:
        checkin_status = db.Column(db.Boolean, default=False)
        checkin_time = db.Column(db.DateTime, nullable=True)
    except:
        # If the columns can't be created, we'll handle it in the app
        pass
    
    def __repr__(self):
        return f'<Registrant {self.first_name} {self.last_name}>'
    
    def to_dict(self):
        data = {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'email': self.email,
            'ticket_type': self.ticket_type,
            'quantity': self.quantity,
            'total_cost': self.total_cost,
            'paid': self.paid,
            'registration_date': self.registration_date.strftime('%Y-%m-%d %H:%M')
        }
        
        # Only include these fields if they exist
        try:
            data['checkin_status'] = self.checkin_status
            if self.checkin_time:
                data['checkin_time'] = self.checkin_time.isoformat()
        except:
            # These fields don't exist in the database yet
            pass
            
        return data

class EventAnalytics(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    metric_name = db.Column(db.String(50), nullable=False)
    metric_value = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'timestamp': self.timestamp.isoformat()
        }