#דף זה בונה את מחלקת משתמשים בתוך המסד נתונים
from werkzeug.security import generate_password_hash, check_password_hash
#יבוא המסד נתונים מתוך תיקית שAPP
from src.DAL.db_instance import db
#יבוא המחלקה האבסטרקטית שמטפלת בשמירה ובמספור
from src.DAL.base import BaseModel # יורש מ-BaseModel
from src.DAL.roles import Role



#יצרתי טבלה של משתמשים
class User(BaseModel):
    __tablename__ = 'users'
    #שמות העמודות וכל המאפיינים שלהם
    username = db.Column(db.String(50), nullable=True)  # 🟢 תוסיפי את זה
    #סיסמה
    password_hash = db.Column(db.String(255), nullable=False)
    #איזה רמת משתמש הוא: מנהל,יכול להעלות מתכונים, צופה במתכונים
    role = db.Column(db.String(50), default=Role.READER.value, nullable=False)  # ראו Role
    #בוליאני אם המנהל אישר לו את בקשתו להעלות מתכונים
    is_approved_uploader = db.Column(db.Boolean, default=False)
    #בוליאני אם המשתמש שלח בקשת קידום שממתינה לאישור
    pending_promotion = db.Column(db.Boolean, default=False)
    #מייל המשתמש
    #unique=True-לא יאפשר שיהיה אתו מייל אלא כל שדה יהיה יחודי
    email = db.Column(db.String(120), unique=True, nullable=False)

    # קביעת סיסמה (hash)
    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    # בדיקת סיסמה
    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def is_admin(self) -> bool:
        return self.role == Role.ADMIN.value

    @property
    def can_upload(self) -> bool:
        """ מנהל, או מעלה מתכונים שאושר על ידי מנהל """
        return self.is_admin or (self.role == Role.UPLOADER.value and bool(self.is_approved_uploader))

    def to_public_dict(self) -> dict:
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "role": self.role,
            "is_approved_uploader": bool(self.is_approved_uploader),
            "pending_promotion": bool(self.pending_promotion),
        }