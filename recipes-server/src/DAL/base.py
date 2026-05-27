#דף זה מבצע מחלקה אבסטרקטיט שיש לה שתי פונקציות
# מייבאים את אובייקט ה-DB שנוצר ב-db_instance.py
from .db_instance import db

#פונקציה בסיסית שושמרת את המתכון בdatabase ומביאה id למתכון
class BaseModel(db.Model):
    __abstract__ = True
    id = db.Column(db.Integer, primary_key=True)

#שומר את השינויים
    def save(self):
        db.session.add(self)
        db.session.commit()