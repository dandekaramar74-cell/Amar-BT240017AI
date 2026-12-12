import unittest
from app import create_app
from models import db
from models.database import User
from services.auth_service import AuthService

class TestAuthModule(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.client = self.app.test_client()

        with self.app.app_context():
            db.create_all()

    def tearDown(self):
        with self.app.app_context():
            db.session.remove()
            db.drop_all()

    def test_user_registration(self):
        with self.app.app_context():
            user, msg = AuthService.register_user('testuser', 'test@nexus.com', 'password123', 'Test Corp')
            self.assertIsNotNone(user)
            self.assertEqual(user.username, 'testuser')
            self.assertTrue(user.check_password('password123'))
            self.assertFalse(user.check_password('wrongpassword'))

    def test_duplicate_user_rejection(self):
        with self.app.app_context():
            AuthService.register_user('uniqueuser', 'unique@nexus.com', 'password123')
            # Duplicate username
            user2, msg2 = AuthService.register_user('uniqueuser', 'diff@nexus.com', 'password123')
            self.assertIsNone(user2)
            self.assertIn('Username already exists', msg2)

    def test_user_authentication(self):
        with self.app.app_context():
            AuthService.register_user('authuser', 'auth@nexus.com', 'mypassword')
            # Valid auth by username
            user1, msg1 = AuthService.authenticate_user('authuser', 'mypassword')
            self.assertIsNotNone(user1)
            # Valid auth by email
            user2, msg2 = AuthService.authenticate_user('auth@nexus.com', 'mypassword')
            self.assertIsNotNone(user2)
            # Invalid credentials
            user3, msg3 = AuthService.authenticate_user('authuser', 'wrongpass')
            self.assertIsNone(user3)

if __name__ == '__main__':
    unittest.main()
