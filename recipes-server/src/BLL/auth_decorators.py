"""
הרשאות.
- דקורטורים לראוטים: @login_required / @admin_required / @uploader_required
  טוענים את המשתמש מהטוקן ושמים אותו ב-g.current_user.
- AuthorizationService: בדיקות שתלויות במשאב עצמו (למשל "בעל המתכון או מנהל").
"""
from functools import wraps
from flask import g
from src.DAL.db_instance import db
from src.DAL.user import User
from src.DAL.roles import Role
from src.BLL.errors import UnauthorizedError, ForbiddenError
from src.BLL.token_service import get_user_id_from_request


def get_current_user_optional():
    """ המשתמש המחובר, או None אם אין טוקן תקף (לראוטים פתוחים לכולם) """
    if 'current_user' not in g:
        user_id = get_user_id_from_request()
        g.current_user = db.session.get(User, user_id) if user_id else None
    return g.current_user


def get_current_user() -> User:
    user = get_current_user_optional()
    if not user:
        raise UnauthorizedError("נדרש אימות")
    return user


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        get_current_user()
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        AuthorizationService.require_admin(get_current_user())
        return fn(*args, **kwargs)
    return wrapper


def uploader_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        AuthorizationService.require_uploader(get_current_user())
        return fn(*args, **kwargs)
    return wrapper


class AuthorizationService:
    @staticmethod
    def require_admin(user: User):
        if not user.is_admin:
            raise ForbiddenError("גישה למנהל בלבד")

    @staticmethod
    def require_uploader(user: User):
        if user.role not in (Role.UPLOADER.value, Role.ADMIN.value):
            raise ForbiddenError("אינך מורשה להעלות מתכון")
        if not user.can_upload:
            raise ForbiddenError("המשתמש עדיין לא אושר על ידי מנהל")

    @staticmethod
    def require_admin_or_owner(user: User, owner_id: int, action_desc: str = "פעולה זו"):
        """ מאפשר גישה רק למנהל או לבעלים של המשאב (owner_id = מי שיצר אותו) """
        if not (user.is_admin or user.id == owner_id):
            raise ForbiddenError(f"{action_desc} מותרת רק למנהל או לבעל המשאב")
