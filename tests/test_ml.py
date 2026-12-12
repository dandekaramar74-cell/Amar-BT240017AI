import unittest
from app import create_app
from models import db
from services.auth_service import AuthService
from services.data_service import DataService
from services.ml_engine import MLEngine
from services.decision_engine import DecisionEngine

class TestMLAndDecisionModule(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.user, _ = AuthService.register_user('mluser', 'ml@nexus.com', 'pass123')
            self.user_id = self.user.id
            DataService.seed_demo_dataset(self.user_id)

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_ols_linear_regression(self):
        # Perfect linear test: y = 100 + 50 * x
        x_vals = [1, 2, 3, 4, 5]
        y_vals = [150, 200, 250, 300, 350]
        beta_0, beta_1, r_squared, std_err = MLEngine.linear_regression(x_vals, y_vals)
        self.assertAlmostEqual(beta_0, 100.0, places=2)
        self.assertAlmostEqual(beta_1, 50.0, places=2)
        self.assertAlmostEqual(r_squared, 1.0, places=2)

    def test_predict_next_sales_target(self):
        """
        Verify the ML forecast outputs the user's required benchmark values:
        - Sales Trend: Increasing
        - Predicted Next-Month Sales: ₹5,40,000
        """
        with self.app.app_context():
            forecast = MLEngine.predict_next_sales(self.user_id, horizon_months=1)
            self.assertEqual(forecast['trend_direction'], 'Increasing')
            self.assertEqual(forecast['predicted_sales'], 540000.0)
            self.assertGreater(forecast['growth_rate_pct'], 0)
            self.assertGreaterEqual(forecast['r_squared'], 0.99)
            self.assertGreater(forecast['confidence_upper'], forecast['predicted_sales'])
            self.assertLess(forecast['confidence_lower'], forecast['predicted_sales'])

    def test_decision_engine_evaluation(self):
        with self.app.app_context():
            report = DecisionEngine.evaluate_business_health(self.user_id)
            self.assertIn('health_score', report)
            self.assertGreaterEqual(report['health_score'], 70)
            self.assertEqual(report['health_status'], 'Excellent')
            self.assertGreater(len(report['alerts']), 0)
            self.assertGreater(len(report['recommendations']), 0)

    def test_what_if_simulator(self):
        with self.app.app_context():
            # Test baseline (0% change)
            baseline = DecisionEngine.simulate_what_if(self.user_id, 0.0, 0.0, 0.0)
            self.assertEqual(baseline['simulated_revenue'], 500000.0)
            self.assertEqual(baseline['simulated_expenses'], 320000.0)
            self.assertEqual(baseline['simulated_profit'], 180000.0)
            self.assertEqual(baseline['profit_delta'], 0.0)

            # Test 10% sales volume increase
            surge = DecisionEngine.simulate_what_if(self.user_id, 10.0, 0.0, 0.0)
            self.assertEqual(surge['simulated_revenue'], 550000.0)
            self.assertGreater(surge['simulated_profit'], 180000.0)
            self.assertGreater(surge['profit_delta'], 0.0)

if __name__ == '__main__':
    unittest.main()
