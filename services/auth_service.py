from models import db
from models.database import User

class AuthService:
    @staticmethod
    def register_user(username, email, password, company_name="Acme Enterprise", currency="₹"):
        """Register a new user if username and email are unique."""
        username = username.strip()
        email = email.strip().lower()

        if not username or not email or not password:
            return None, "All fields are required."

        if User.query.filter_by(username=username).first():
            return None, "Username already exists."

        if User.query.filter_by(email=email).first():
            return None, "Email already registered."

        user = User(
            username=username,
            email=email,
            company_name=company_name,
            currency=currency
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user, "Registration successful."

    @staticmethod
    def authenticate_user(username_or_email, password):
        """Authenticate user by username or email."""
        identifier = username_or_email.strip()
        user = User.query.filter(
            (User.username == identifier) | (User.email == identifier.lower())
        ).first()

        if not user or not user.check_password(password):
            return None, "Invalid credentials."

        return user, "Login successful."

    @staticmethod
    def get_user_by_id(user_id):
        return db.session.get(User, user_id)
