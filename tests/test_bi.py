import unittest
from app import create_app
from models import db
from services.auth_service import AuthService
from services.data_service import DataService
from services.bi_engine import BIEngine

class TestBIModule(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.user, _ = AuthService.register_user('biuser', 'bi@nexus.com', 'pass123')
            self.user_id = self.user.id
            # Seed standard user benchmark data
            DataService.seed_demo_dataset(self.user_id)

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_summary_kpis_calculation(self):
        with self.app.app_context():
            kpis = BIEngine.get_summary_kpis(self.user_id)
            
            # Verify active period benchmark figures
            self.assertEqual(kpis['revenue'], 500000.0)
            self.assertEqual(kpis['expenses'], 320000.0)
            self.assertEqual(kpis['profit'], 180000.0)
            self.assertEqual(kpis['profit_margin_pct'], 36.0)
            self.assertEqual(kpis['customers_count'], 360)
            self.assertEqual(kpis['products_sold'], 1050)
            self.assertEqual(kpis['best_selling_product'], 'AI Analytics Pro Module')

    def test_monthly_trends_data(self):
        with self.app.app_context():
            trends = BIEngine.get_monthly_trends(self.user_id)
            self.assertEqual(len(trends['periods']), 6)
            self.assertEqual(trends['periods'][-1], '2026-09')
            self.assertEqual(trends['revenues'][-1], 500000.0)
            self.assertEqual(trends['expenses'][-1], 320000.0)

    def test_expense_breakdown(self):
        with self.app.app_context():
            breakdown = BIEngine.get_expense_breakdown(self.user_id)
            self.assertIn('Payroll', breakdown['categories'])
            self.assertIn('Marketing', breakdown['categories'])
            self.assertEqual(breakdown['total_expense'], 320000.0)

    def test_best_selling_products(self):
        with self.app.app_context():
            products = BIEngine.get_best_selling_products(self.user_id, limit=3)
            self.assertGreater(len(products), 0)
            top = products[0]
            self.assertEqual(top['product_name'], 'AI Analytics Pro Module')
            self.assertEqual(top['total_revenue'], 150000.0)

if __name__ == '__main__':
    unittest.main()
