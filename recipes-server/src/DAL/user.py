#דף זה בונה את מחלקת משתמשים בתוך המסד נתונים
from werkzeug.security import generate_password_hash, check_password_hash
#יבוא המסד נתונים מתוך תיקית שAPP
from src.DAL.db_instance import db
#יבוא המחלקה האבסטרקטית שמטפלת בשמירה ובמספור
from src.DAL.base import BaseModel # יורש מ-BaseModel

#יצרתי טבלה של משתמשים
class User(BaseModel):
    __tablename__ = 'users'
    #שמות העמודות וכל המאפיינים שלהם

    #סיסמה
    password_hash = db.Column(db.String(255), nullable=False)
    #איזה רמת משתמש הוא: מנהל,יכול להעלות מתכונים, צופה במתכונים
    role = db.Column(db.String(50), default='reader')  # admin / uploader / reader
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