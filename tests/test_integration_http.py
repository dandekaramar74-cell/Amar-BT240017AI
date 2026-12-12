import unittest
from app import create_app
from models import db
from models.database import User
from services.auth_service import AuthService
from services.data_service import DataService

class TestHttpRoutes(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()
            self.user, _ = AuthService.register_user('webuser', 'web@nexus.com', 'password123')
            DataService.seed_demo_dataset(self.user.id)

    def test_pages_flow(self):
        # 1. Login page accessible
        res = self.client.get('/login')
        self.assertEqual(res.status_code, 200)

        # 2. Login POST
        login_res = self.client.post('/login', data={
            'action': 'login',
            'identifier': 'webuser',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Executive BI Dashboard', login_res.data)

        # 3. Dashboard page
        res = self.client.get('/dashboard')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'500,000', res.data)
        self.assertIn(b'320,000', res.data)
        self.assertIn(b'180,000', res.data)
        self.assertIn(b'540,000', res.data)

        # 4. Data management page
        res = self.client.get('/data')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Business Data Management', res.data)

        # 5. Predictions page
        res = self.client.get('/predictions')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Machine Learning Forecast', res.data)

        # 6. Decision Support page
        res = self.client.get('/decisions')
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'AI Decision Support', res.data)

        # 7. API Endpoints
        kpi_res = self.client.get('/api/kpis')
        self.assertEqual(kpi_res.status_code, 200)
        data = kpi_res.get_json()
        self.assertEqual(data['revenue'], 500000.0)
        self.assertEqual(data['expenses'], 320000.0)
        self.assertEqual(data['profit'], 180000.0)

        whatif_res = self.client.post('/api/decisions/what-if', json={'volume_pct': 10, 'price_pct': 5, 'expense_pct': -5})
        self.assertEqual(whatif_res.status_code, 200)
        whatif_data = whatif_res.get_json()
        self.assertGreater(whatif_data['simulated_profit'], 180000.0)

if __name__ == '__main__':
    unittest.main()
