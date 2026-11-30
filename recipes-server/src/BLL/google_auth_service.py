"""
התחברות עם Google.
הלקוח מקבל מ-Google "ID token" (JWT חתום), שולח אותו לשרת, והשרת מאמת אותו
מול המפתחות הציבוריים של Google. רק אחרי אימות מוצלח סומכים על המייל שבתוכו.
"""
import secrets
from google.oauth2 import id_token as google_id_token
from google.auth.transport import requests as google_requests

from src.config import Config
from src.DAL.db_instance import db
from src.DAL.user import User
from src.DAL.roles import Role
from src.BLL.errors import ValidationError, UnauthorizedError

_request = google_requests.Request()


def apply_admin_emails(user: User) -> None:
    """ משתמש שהמייל שלו ב-ADMIN_EMAILS מקבל הרשאת מנהל """
    if user.email and user.email.lower() in Config.ADMIN_EMAILS and not user.is_admin:
        user.role = Role.ADMIN.value
        user.is_approved_uploader = True
        user.pending_promotion = False


def login_with_google(credential: str) -> User:
    if not Config.GOOGLE_CLIENT_ID:
        raise ValidationError("התחברות עם Google לא הוגדרה בשרת")
    if not credential:
        raise ValidationError("חסר אסימון Google")

    try:
        info = google_id_token.verify_oauth2_token(credential, _request, Config.GOOGLE_CLIENT_ID)
    except ValueError:
        raise UnauthorizedError("אימות מול Google נכשל")

    email = (info.get('email') or '').strip().lower()
    if not email or not info.get('email_verified'):
        raise UnauthorizedError("חשבון Google ללא מייל מאומת")

    user = User.query.filter(db.func.lower(User.email) == email).first()
    if not user:
        user = User(email=email, username=info.get('name') or email.split('@')[0], role=Role.READER.value)
        # למשתמשי Google אין סיסמה - שומרים hash של ערך אקראי שאף אחד לא יודע
        user.set_password(secrets.token_urlsafe(32))
        db.session.add(user)
    elif not user.username and info.get('name'):
        user.username = info.get('name')

    apply_admin_emails(user)
    db.session.commit()
    return user
