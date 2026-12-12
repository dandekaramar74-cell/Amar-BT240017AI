import csv
import io
from datetime import datetime
from models import db
from models.database import BusinessRecord, Sale, Expense, PredictionHistory, BusinessAlert

class DataService:
    @staticmethod
    def add_business_record(user_id, period_date, revenue, expenses, customers_count=0, products_sold=0, notes=""):
        """Add or update an aggregated periodic business record."""
        revenue = float(revenue)
        expenses = float(expenses)
        profit = revenue - expenses

        # Check if record for this period already exists
        record = BusinessRecord.query.filter_by(user_id=user_id, period_date=period_date).first()
        if record:
            record.revenue = revenue
            record.expenses = expenses
            record.profit = profit
            record.customers_count = int(customers_count)
            record.products_sold = int(products_sold)
            record.notes = notes
        else:
            record = BusinessRecord(
                user_id=user_id,
                period_date=period_date,
                revenue=revenue,
                expenses=expenses,
                profit=profit,
                customers_count=int(customers_count),
                products_sold=int(products_sold),
                notes=notes
            )
            db.session.add(record)

        db.session.commit()
        return record

    @staticmethod
    def add_sale(user_id, date, product_name, category, units_sold, unit_price, customer_id=None):
        """Add an individual sales transaction."""
        units = int(units_sold)
        price = float(unit_price)
        total = units * price

        sale = Sale(
            user_id=user_id,
            date=date,
            product_name=product_name.strip(),
            category=category.strip(),
            units_sold=units,
            unit_price=price,
            total_amount=total,
            customer_id=customer_id
        )
        db.session.add(sale)
        db.session.commit()
        return sale

    @staticmethod
    def add_expense(user_id, date, category, amount, description=""):
        """Add an individual expense transaction."""
        expense = Expense(
            user_id=user_id,
            date=date,
            category=category.strip(),
            amount=float(amount),
            description=description
        )
        db.session.add(expense)
        db.session.commit()
        return expense

    @staticmethod
    def delete_record(model_class, record_id, user_id):
        """Generic safe deletion for a user-owned entity."""
        record = model_class.query.filter_by(id=record_id, user_id=user_id).first()
        if record:
            db.session.delete(record)
            db.session.commit()
            return True
        return False

    @staticmethod
    def parse_and_import_csv(user_id, file_content_str, data_type='business_records'):
        """
        Parses CSV input and imports rows into the database.
        data_type can be: 'business_records', 'sales', or 'expenses'.
        """
        reader = csv.DictReader(io.StringIO(file_content_str))
        imported_count = 0
        errors = []

        # Normalize column header names to lowercase and strip whitespace
        if not reader.fieldnames:
            return 0, ["CSV file is empty or malformed."]

        normalized_headers = {k.strip().lower(): k for k in reader.fieldnames if k}

        for row_idx, row in enumerate(reader, start=1):
            try:
                # helper to get case-insensitive key
                def get_val(*aliases, default=""):
                    for alias in aliases:
                        if alias.lower() in normalized_headers:
                            orig_key = normalized_headers[alias.lower()]
                            return row.get(orig_key, default).strip()
                    return default

                if data_type == 'business_records':
                    period = get_val('period_date', 'period', 'date', 'month')
                    rev = float(get_val('revenue', 'sales', 'turnover', default='0'))
                    exp = float(get_val('expenses', 'expense', 'costs', default='0'))
                    cust = int(get_val('customers_count', 'customers', default='0') or 0)
                    prod = int(get_val('products_sold', 'products', 'units', default='0') or 0)
                    notes = get_val('notes', 'description', default='')

                    if period:
                        DataService.add_business_record(user_id, period, rev, exp, cust, prod, notes)
                        imported_count += 1

                elif data_type == 'sales':
                    date_val = get_val('date', 'sale_date', default=datetime.now().strftime('%Y-%m-%d'))
                    prod_name = get_val('product_name', 'product', 'item')
                    cat = get_val('category', default='General')
                    units = int(get_val('units_sold', 'units', 'quantity', default='1') or 1)
                    price = float(get_val('unit_price', 'price', default='0') or 0)
                    cust = get_val('customer_id', 'customer', default=None)

                    if prod_name and price > 0:
                        DataService.add_sale(user_id, date_val, prod_name, cat, units, price, cust)
                        imported_count += 1

                elif data_type == 'expenses':
                    date_val = get_val('date', 'expense_date', default=datetime.now().strftime('%Y-%m-%d'))
                    cat = get_val('category', default='Operations')
                    amt = float(get_val('amount', 'cost', default='0') or 0)
                    desc = get_val('description', 'notes', default='')

                    if amt > 0:
                        DataService.add_expense(user_id, date_val, cat, amt, desc)
                        imported_count += 1

            except Exception as e:
                errors.append(f"Row {row_idx}: {str(e)}")

        return imported_count, errors

    @staticmethod
    def seed_demo_dataset(user_id):
        """
        Seeds complete, realistic business data that matches the user's specification:
        Current Period Revenue: ₹5,00,000
        Current Period Expenses: ₹3,20,000
        Current Period Profit: ₹1,80,000
        Sales Trend: Increasing
        Predicted Next-Month Sales: ₹5,40,000
        """
        # Clear existing data for a clean benchmark demonstration
        BusinessRecord.query.filter_by(user_id=user_id).delete()
        Sale.query.filter_by(user_id=user_id).delete()
        Expense.query.filter_by(user_id=user_id).delete()
        PredictionHistory.query.filter_by(user_id=user_id).delete()
        BusinessAlert.query.filter_by(user_id=user_id).delete()
        db.session.commit()

        # 6-Month progression establishing an upward trend of ₹40,000 / month,
        # landing at exactly ₹5,00,000 in Month 6, predicting exactly ₹5,40,000 for next month!
        monthly_series = [
            {"period": "2026-04", "revenue": 300000.0, "expenses": 200000.0, "cust": 180, "prod": 520, "notes": "Q1 Baseline"},
            {"period": "2026-05", "revenue": 340000.0, "expenses": 225000.0, "cust": 215, "prod": 610, "notes": "Campaign Launch"},
            {"period": "2026-06", "revenue": 380000.0, "expenses": 250000.0, "cust": 250, "prod": 700, "notes": "Market Expansion"},
            {"period": "2026-07", "revenue": 420000.0, "expenses": 275000.0, "cust": 290, "prod": 810, "notes": "Enterprise Tier added"},
            {"period": "2026-08", "revenue": 460000.0, "expenses": 298000.0, "cust": 325, "prod": 930, "notes": "Strong Retention"},
            {"period": "2026-09", "revenue": 500000.0, "expenses": 320000.0, "cust": 360, "prod": 1050, "notes": "Current Active Month"}
        ]

        for item in monthly_series:
            DataService.add_business_record(
                user_id=user_id,
                period_date=item["period"],
                revenue=item["revenue"],
                expenses=item["expenses"],
                customers_count=item["cust"],
                products_sold=item["prod"],
                notes=item["notes"]
            )

        # Detailed product sales for current active month (summing to ₹5,00,000)
        demo_sales = [
            ("2026-09-02", "Enterprise Cloud Suite", "Software", 4, 35000.0, "CUST-101"),    # 1,40,000
            ("2026-09-05", "AI Analytics Pro Module", "Software", 6, 25000.0, "CUST-102"),   # 1,50,000 (Best-selling by rev)
            ("2026-09-10", "Hardware Gateway Hub", "Hardware", 12, 6000.0, "CUST-103"),      # 72,000
            ("2026-09-15", "Consulting & Onboarding", "Services", 5, 12000.0, "CUST-104"),   # 60,000
            ("2026-09-20", "Support Maintenance Pass", "Services", 15, 3200.0, "CUST-105"),  # 48,000
            ("2026-09-24", "Developer API Tier", "Subscription", 20, 1500.0, "CUST-106"),   # 30,000
        ]
        for dt, prod, cat, units, price, cust in demo_sales:
            DataService.add_sale(user_id, dt, prod, cat, units, price, cust)

        # Detailed expenses for current active month (summing to ₹3,20,000)
        demo_expenses = [
            ("2026-09-01", "Payroll", 140000.0, "Engineering & Operations staff salaries"),
            ("2026-09-03", "Marketing", 65000.0, "Digital ad campaigns & lead gen"),
            ("2026-09-05", "Rent & Utilities", 45000.0, "Office lease and cloud server infrastructure"),
            ("2026-09-08", "Operations", 38000.0, "Software subscriptions & equipment"),
            ("2026-09-12", "Logistics", 22000.0, "Shipping, hardware fulfillment & travel"),
            ("2026-09-18", "Legal & Compliance", 10000.0, "Audits and business filings"),
        ]
        for dt, cat, amt, desc in demo_expenses:
            DataService.add_expense(user_id, dt, cat, amt, desc)

        return True
