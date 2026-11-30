"""
הגדרות האפליקציה - נקראות ממשתני סביבה / מקובץ .env (שלא נכנס ל-git).
ראו .env.example לרשימת המשתנים.
"""
import os
from dotenv import load_dotenv

SERVER_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(SERVER_ROOT, '.env'))

_DEV_SECRET = 'dev-secret-key-change-in-production'


def _bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).strip().lower() in ('1', 'true', 'yes', 'on')


class Config:
    DEBUG = _bool('FLASK_DEBUG', False)
    SECRET_KEY = os.environ.get('SECRET_KEY') or _DEV_SECRET
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///recipes.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = [o.strip() for o in os.environ.get('CORS_ORIGINS', 'http://localhost:4200').split(',') if o.strip()]
    MAX_CONTENT_LENGTH = int(os.environ.get('MAX_UPLOAD_MB', '10')) * 1024 * 1024

    # מיילים שתמיד יקבלו הרשאת מנהל (בכל שיטת התחברות), מופרדים בפסיק
    ADMIN_EMAILS = {e.strip().lower() for e in os.environ.get('ADMIN_EMAILS', '').split(',') if e.strip()}

    # התחברות עם Google - Client ID מ-Google Cloud Console (לא סודי)
    GOOGLE_CLIENT_ID = os.environ.get('GOOGLE_CLIENT_ID', '').strip()

    @classmethod
    def validate(cls):
        if cls.SECRET_KEY == _DEV_SECRET:
            if not cls.DEBUG:
                raise RuntimeError("SECRET_KEY לא הוגדר. יש להגדיר אותו בקובץ .env (ראו .env.example)")
            print("⚠️  משתמש ב-SECRET_KEY של פיתוח - אין להשתמש בזה בפרודקשן")
