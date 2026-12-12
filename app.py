import os
import sys

if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from config import Config
from models import db
from models.database import User, BusinessRecord, Sale, Expense, PredictionHistory, BusinessAlert
from services.auth_service import AuthService
from services.data_service import DataService
from services.bi_engine import BIEngine
from services.ml_engine import MLEngine
from services.decision_engine import DecisionEngine

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Login required decorator
    def login_required(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                flash('Please log in to access this page.', 'warning')
                return redirect(url_for('login'))
            return f(*args, **kwargs)
        return decorated_function

    # Template context processor for common user data
    @app.context_processor
    def inject_user():
        if 'user_id' in session:
            user = AuthService.get_user_by_id(session['user_id'])
            return {'current_user': user}
        return {'current_user': None}

    # ----------------------------------------------------
    # Web Routes (Pages)
    # ----------------------------------------------------

    @app.route('/')
    def index():
        if 'user_id' in session:
            return redirect(url_for('dashboard'))
        return redirect(url_for('login'))

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if 'user_id' in session:
            return redirect(url_for('dashboard'))

        if request.method == 'POST':
            action = request.form.get('action')

            if action == 'register':
                username = request.form.get('username')
                email = request.form.get('email')
                password = request.form.get('password')
                company = request.form.get('company_name', 'Acme Enterprise')

                user, msg = AuthService.register_user(username, email, password, company)
                if user:
                    session['user_id'] = user.id
                    session['username'] = user.username
                    # Automatically seed initial benchmark data for immediate value
                    DataService.seed_demo_dataset(user.id)
                    flash(f'Welcome, {user.username}! Account created and sample business data initialized.', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash(msg, 'danger')

            else:  # Login
                identifier = request.form.get('identifier')
                password = request.form.get('password')

                user, msg = AuthService.authenticate_user(identifier, password)
                if user:
                    session['user_id'] = user.id
                    session['username'] = user.username
                    flash(f'Welcome back, {user.username}!', 'success')
                    return redirect(url_for('dashboard'))
                else:
                    flash(msg, 'danger')

        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.clear()
        flash('You have been safely logged out.', 'info')
        return redirect(url_for('login'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        user_id = session['user_id']
        period_filter = request.args.get('period')
        
        # Ensure demo data exists if empty
        if not BusinessRecord.query.filter_by(user_id=user_id).first():
            DataService.seed_demo_dataset(user_id)

        kpis = BIEngine.get_summary_kpis(user_id, period_filter)
        forecast = MLEngine.predict_next_sales(user_id)
        all_periods = [r.period_date for r in BusinessRecord.query.filter_by(user_id=user_id).order_by(BusinessRecord.period_date.desc()).all()]

        return render_template(
            'dashboard.html',
            kpis=kpis,
            forecast=forecast,
            all_periods=all_periods,
            active_period=kpis.get('active_period')
        )

    @app.route('/data')
    @login_required
    def data_management():
        user_id = session['user_id']
        records = BusinessRecord.query.filter_by(user_id=user_id).order_by(BusinessRecord.period_date.desc()).all()
        sales = Sale.query.filter_by(user_id=user_id).order_by(Sale.date.desc()).limit(50).all()
        expenses = Expense.query.filter_by(user_id=user_id).order_by(Expense.date.desc()).limit(50).all()

        return render_template(
            'data_management.html',
            records=records,
            sales=sales,
            expenses=expenses
        )

    @app.route('/predictions')
    @login_required
    def predictions():
        user_id = session['user_id']
        horizon = int(request.args.get('horizon', 3))
        forecast = MLEngine.predict_next_sales(user_id, horizon_months=horizon)
        anomalies = MLEngine.detect_anomalies(user_id)
        kpis = BIEngine.get_summary_kpis(user_id)
        history = PredictionHistory.query.filter_by(user_id=user_id).order_by(PredictionHistory.created_at.desc()).limit(10).all()

        return render_template(
            'predictions.html',
            forecast=forecast,
            anomalies=anomalies,
            kpis=kpis,
            history=history,
            horizon=horizon
        )

    @app.route('/decisions')
    @login_required
    def decisions():
        user_id = session['user_id']
        health_report = DecisionEngine.evaluate_business_health(user_id)
        return render_template('decisions.html', report=health_report)

    # ----------------------------------------------------
    # REST API Endpoints (For Charts, AJAX & Modals)
    # ----------------------------------------------------

    @app.route('/api/kpis')
    @login_required
    def api_kpis():
        period = request.args.get('period')
        return jsonify(BIEngine.get_summary_kpis(session['user_id'], period))

    @app.route('/api/trends')
    @login_required
    def api_trends():
        return jsonify(BIEngine.get_monthly_trends(session['user_id']))

    @app.route('/api/expenses/breakdown')
    @login_required
    def api_expense_breakdown():
        return jsonify(BIEngine.get_expense_breakdown(session['user_id']))

    @app.route('/api/products/best-sellers')
    @login_required
    def api_best_sellers():
        return jsonify(BIEngine.get_best_selling_products(session['user_id'], limit=5))

    @app.route('/api/predictions/sales')
    @login_required
    def api_predictions():
        horizon = int(request.args.get('horizon', 3))
        return jsonify(MLEngine.predict_next_sales(session['user_id'], horizon_months=horizon))

    @app.route('/api/decisions/what-if', methods=['POST'])
    @login_required
    def api_what_if():
        data = request.get_json() or {}
        volume = float(data.get('volume_pct', 0.0))
        price = float(data.get('price_pct', 0.0))
        expense = float(data.get('expense_pct', 0.0))

        result = DecisionEngine.simulate_what_if(
            user_id=session['user_id'],
            sales_volume_pct=volume,
            price_change_pct=price,
            expense_change_pct=expense
        )
        return jsonify(result)

    @app.route('/api/data/record', methods=['POST'])
    @login_required
    def api_add_record():
        user_id = session['user_id']
        period = request.form.get('period_date')
        rev = request.form.get('revenue', 0.0)
        exp = request.form.get('expenses', 0.0)
        cust = request.form.get('customers_count', 0)
        prod = request.form.get('products_sold', 0)
        notes = request.form.get('notes', '')

        if not period:
            return jsonify({'success': False, 'error': 'Period is required (YYYY-MM).'}), 400

        record = DataService.add_business_record(user_id, period, rev, exp, cust, prod, notes)
        return jsonify({'success': True, 'record': record.to_dict()})

    @app.route('/api/data/sale', methods=['POST'])
    @login_required
    def api_add_sale():
        user_id = session['user_id']
        date_val = request.form.get('date')
        product = request.form.get('product_name')
        category = request.form.get('category', 'General')
        units = request.form.get('units_sold', 1)
        price = request.form.get('unit_price', 0.0)
        cust = request.form.get('customer_id')

        if not product or not price:
            return jsonify({'success': False, 'error': 'Product name and price required.'}), 400

        sale = DataService.add_sale(user_id, date_val, product, category, units, price, cust)
        return jsonify({'success': True, 'sale': sale.to_dict()})

    @app.route('/api/data/expense', methods=['POST'])
    @login_required
    def api_add_expense():
        user_id = session['user_id']
        date_val = request.form.get('date')
        category = request.form.get('category', 'Operations')
        amount = request.form.get('amount', 0.0)
        desc = request.form.get('description', '')

        if not amount:
            return jsonify({'success': False, 'error': 'Expense amount is required.'}), 400

        expense = DataService.add_expense(user_id, date_val, category, amount, desc)
        return jsonify({'success': True, 'expense': expense.to_dict()})

    @app.route('/api/data/upload-csv', methods=['POST'])
    @login_required
    def api_upload_csv():
        user_id = session['user_id']
        data_type = request.form.get('data_type', 'business_records')
        file = request.files.get('file')

        if not file or not file.filename:
            return jsonify({'success': False, 'error': 'No file uploaded.'}), 400

        try:
            content = file.read().decode('utf-8', errors='ignore')
            count, errors = DataService.parse_and_import_csv(user_id, content, data_type)
            return jsonify({
                'success': True,
                'imported_count': count,
                'errors': errors
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    @app.route('/api/data/seed-demo', methods=['POST'])
    @login_required
    def api_seed_demo():
        user_id = session['user_id']
        DataService.seed_demo_dataset(user_id)
        return jsonify({'success': True, 'message': 'Demo business benchmark data seeded successfully.'})

    @app.route('/api/data/delete/<entity_type>/<int:record_id>', methods=['POST', 'DELETE'])
    @login_required
    def api_delete_record(entity_type, record_id):
        user_id = session['user_id']
        mapping = {
            'record': BusinessRecord,
            'sale': Sale,
            'expense': Expense
        }
        model_cls = mapping.get(entity_type)
        if not model_cls:
            return jsonify({'success': False, 'error': 'Invalid entity type.'}), 400

        deleted = DataService.delete_record(model_cls, record_id, user_id)
        return jsonify({'success': deleted})

    return app

if __name__ == '__main__':
    application = create_app()
    print("=" * 60)
    print("🚀 AI Decision Intelligence Platform running on http://127.0.0.1:5000")
    print("=" * 60)
    application.run(host='0.0.0.0', port=5000, debug=True)
