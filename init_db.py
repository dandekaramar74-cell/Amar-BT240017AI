import sys
import io

# Ensure UTF-8 output on Windows console
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app import create_app
from models import db
from models.database import User
from services.auth_service import AuthService
from services.data_service import DataService

def init_database():
    app = create_app()
    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin, msg = AuthService.register_user(
                username='admin',
                email='admin@nexus.com',
                password='admin123',
                company_name='Nexus Enterprise Solutions',
                currency='₹'
            )
            print(f"Created default user: admin / admin123 ({msg})")

        # Ensure demo benchmark dataset is seeded for admin
        DataService.seed_demo_dataset(admin.id)
        print("Successfully seeded benchmark dataset (Revenue: ₹5,00,000 | Expenses: ₹3,20,000 | Profit: ₹1,80,000 | Predicted: ₹5,40,000)")

if __name__ == '__main__':
    init_database()
