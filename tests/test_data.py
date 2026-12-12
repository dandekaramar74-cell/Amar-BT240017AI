import unittest
from app import create_app
from models import db
from models.database import User, BusinessRecord, Sale, Expense
from services.auth_service import AuthService
from services.data_service import DataService

class TestDataModule(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.user, _ = AuthService.register_user('datauser', 'data@nexus.com', 'pass123')
            self.user_id = self.user.id

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_add_business_record(self):
        with self.app.app_context():
            record = DataService.add_business_record(
                user_id=self.user_id,
                period_date='2026-09',
                revenue=500000.0,
                expenses=320000.0,
                customers_count=360,
                products_sold=1050,
                notes='Benchmark Test'
            )
            self.assertEqual(record.revenue, 500000.0)
            self.assertEqual(record.expenses, 320000.0)
            self.assertEqual(record.profit, 180000.0)

    def test_csv_import_business_records(self):
        with self.app.app_context():
            csv_content = """period_date,revenue,expenses,customers_count,products_sold,notes
2026-07,420000,275000,290,810,Q3 Start
2026-08,460000,298000,325,930,August Push
"""
            imported, errors = DataService.parse_and_import_csv(self.user_id, csv_content, 'business_records')
            self.assertEqual(imported, 2)
            self.assertEqual(len(errors), 0)

            records = BusinessRecord.query.filter_by(user_id=self.user_id).all()
            self.assertEqual(len(records), 2)

    def test_seed_demo_dataset(self):
        with self.app.app_context():
            success = DataService.seed_demo_dataset(self.user_id)
            self.assertTrue(success)

            records = BusinessRecord.query.filter_by(user_id=self.user_id).order_by(BusinessRecord.period_date.asc()).all()
            self.assertEqual(len(records), 6)

            # Check benchmark month
            active = records[-1]
            self.assertEqual(active.period_date, '2026-09')
            self.assertEqual(active.revenue, 500000.0)
            self.assertEqual(active.expenses, 320000.0)
            self.assertEqual(active.profit, 180000.0)

            # Check sales and expenses seeded
            sales_count = Sale.query.filter_by(user_id=self.user_id).count()
            self.assertGreater(sales_count, 0)
            exp_count = Expense.query.filter_by(user_id=self.user_id).count()
            self.assertGreater(exp_count, 0)

if __name__ == '__main__':
    unittest.main()
