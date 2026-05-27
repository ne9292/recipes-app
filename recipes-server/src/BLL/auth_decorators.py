from src.DAL.user import User


class AuthorizationService:
    @staticmethod
    def require_login(user: User):
        if not user:
            raise PermissionError("משתמש לא מחובר")

    @staticmethod
    def require_admin(user: User):
        AuthorizationService.require_login(user)
        if user.role.lower() != "admin":
            raise PermissionError("גישה למנהל בלבד")

    @staticmethod
    def require_uploader(user: User):
        AuthorizationService.require_login(user)
        if user.role.lower() not in ("uploader", "admin"):
            raise PermissionError("אינך מורשה להעלות מתכון")
        if user.role.lower() == "uploader" and not user.is_approved_uploader:
            raise PermissionError("המשתמש עדיין לא אושר על ידי מנהל")
