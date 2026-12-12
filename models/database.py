from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from models import db

class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    company_name = db.Column(db.String(120), default="Acme Enterprise")
    currency = db.Column(db.String(10), default="₹")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    business_records = db.relationship('BusinessRecord', backref='user', lazy=True, cascade='all, delete-orphan')
    sales = db.relationship('Sale', backref='user', lazy=True, cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='user', lazy=True, cascade='all, delete-orphan')
    predictions = db.relationship('PredictionHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    alerts = db.relationship('BusinessAlert', backref='user', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'company_name': self.company_name,
            'currency': self.currency,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class BusinessRecord(db.Model):
    """Monthly or periodic aggregated business snapshot."""
    __tablename__ = 'business_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    period_date = db.Column(db.String(10), nullable=False, index=True)  # YYYY-MM
    revenue = db.Column(db.Float, nullable=False, default=0.0)
    expenses = db.Column(db.Float, nullable=False, default=0.0)
    profit = db.Column(db.Float, nullable=False, default=0.0)
    customers_count = db.Column(db.Integer, default=0)
    products_sold = db.Column(db.Integer, default=0)
    notes = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'period_date': self.period_date,
            'revenue': round(self.revenue, 2),
            'expenses': round(self.expenses, 2),
            'profit': round(self.profit, 2),
            'profit_margin': round((self.profit / self.revenue * 100), 2) if self.revenue > 0 else 0.0,
            'customers_count': self.customers_count,
            'products_sold': self.products_sold,
            'notes': self.notes or ''
        }


class Sale(db.Model):
    """Detailed sales transactions."""
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.String(10), nullable=False, index=True)  # YYYY-MM-DD
    product_name = db.Column(db.String(120), nullable=False, index=True)
    category = db.Column(db.String(80), nullable=False, default="General")
    units_sold = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    total_amount = db.Column(db.Float, nullable=False, default=0.0)
    customer_id = db.Column(db.String(80), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'product_name': self.product_name,
            'category': self.category,
            'units_sold': self.units_sold,
            'unit_price': round(self.unit_price, 2),
            'total_amount': round(self.total_amount, 2),
            'customer_id': self.customer_id or ''
        }


class Expense(db.Model):
    """Detailed business operational expenses."""
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    date = db.Column(db.String(10), nullable=False, index=True)  # YYYY-MM-DD
    category = db.Column(db.String(80), nullable=False, index=True)  # Marketing, Operations, Payroll, Rent, Logistics, Other
    amount = db.Column(db.Float, nullable=False, default=0.0)
    description = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'date': self.date,
            'category': self.category,
            'amount': round(self.amount, 2),
            'description': self.description or ''
        }


class PredictionHistory(db.Model):
    """Stored ML predictions and trends."""
    __tablename__ = 'prediction_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    metric_name = db.Column(db.String(50), nullable=False)  # Sales, Revenue, Profit
    horizon_label = db.Column(db.String(50), nullable=False)  # Next Month, Q1, etc.
    predicted_value = db.Column(db.Float, nullable=False)
    confidence_lower = db.Column(db.Float, nullable=True)
    confidence_upper = db.Column(db.Float, nullable=True)
    trend_direction = db.Column(db.String(20), default="Increasing")  # Increasing, Decreasing, Stable
    model_name = db.Column(db.String(50), default="Linear/Polynomial OLS")
    growth_rate_pct = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'metric_name': self.metric_name,
            'horizon_label': self.horizon_label,
            'predicted_value': round(self.predicted_value, 2),
            'confidence_lower': round(self.confidence_lower, 2) if self.confidence_lower else None,
            'confidence_upper': round(self.confidence_upper, 2) if self.confidence_upper else None,
            'trend_direction': self.trend_direction,
            'model_name': self.model_name,
            'growth_rate_pct': round(self.growth_rate_pct, 2),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else ''
        }


class BusinessAlert(db.Model):
    """AI Decision Engine notifications and strategic recommendations."""
    __tablename__ = 'business_alerts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    alert_type = db.Column(db.String(50), nullable=False)  # warning, success, info, recommendation
    severity = db.Column(db.String(20), default="medium")  # high, medium, low
    title = db.Column(db.String(150), nullable=False)
    message = db.Column(db.Text, nullable=False)
    recommendation = db.Column(db.Text, nullable=True)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            'id': self.id,
            'alert_type': self.alert_type,
            'severity': self.severity,
            'title': self.title,
            'message': self.message,
            'recommendation': self.recommendation or '',
            'is_read': self.is_read,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else ''
        }
