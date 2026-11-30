"""
משתמשים: הרשמה, התחברות, בקשות והרשאות העלאה.
"""
import re
from src.DAL.db_instance import db
from src.DAL.user import User
from src.DAL.roles import Role
from src.BLL.errors import ValidationError, UnauthorizedError, NotFoundError, ConflictError
from src.BLL.google_auth_service import apply_admin_emails

MIN_PASSWORD_LENGTH = 6
_EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def normalize_email(email) -> str:
    return (email or '').strip().lower()


def find_by_email(email: str):
    return User.query.filter(db.func.lower(User.email) == normalize_email(email)).first()


def register(email: str, password: str, username: str = None) -> User:
    email = normalize_email(email)
    password = password or ''
    username = (username or '').strip()[:50] or None

    if not email or not password:
        raise ValidationError("חסרים פרטים")
    if not _EMAIL_RE.match(email):
        raise ValidationError("כתובת מייל לא תקינה")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValidationError(f"הסיסמה חייבת להכיל לפחות {MIN_PASSWORD_LENGTH} תווים")
    if find_by_email(email):
        raise ConflictError("משתמש עם המייל הזה כבר קיים")

    user = User(email=email, username=username, role=Role.READER.value)
    user.set_password(password)
    apply_admin_emails(user)
    db.session.add(user)
    db.session.commit()
    return user


def authenticate(email: str, password: str) -> User:
    user = find_by_email(email)
    if not user or not user.check_password(password or ''):
        raise UnauthorizedError("מייל או סיסמה שגויים")
    return user


def request_promotion(user: User) -> None:
    if user.can_upload:
        raise ValidationError("כבר יש לך הרשאה לשתף מתכונים")
    if user.pending_promotion:
        raise ValidationError("הבקשה שלך כבר ממתינה לאישור מנהל")
    user.pending_promotion = True
    db.session.commit()


def approve_uploader(user_id) -> User:
    if not user_id:
        raise ValidationError("חסר user_id לאישור")
    user = db.session.get(User, user_id)
    if not user:
        raise NotFoundError("המשתמש לא נמצא")
    if user.is_admin:
        raise ValidationError("המשתמש הוא מנהל וכבר מורשה להעלות מתכונים")
    user.role = Role.UPLOADER.value
    user.is_approved_uploader = True
    user.pending_promotion = False
    db.session.commit()
    return user


def list_users() -> list:
    return [u.to_public_dict() for u in User.query.order_by(User.id).all()]
