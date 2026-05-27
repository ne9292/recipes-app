#יוצר מסד נתונים
from flask_sqlalchemy import SQLAlchemy

# יצירת אובייקט ה-SQLAlchemy באופן גלובלי, *ללא קישור* לאפליקציה עדיין.
db = SQLAlchemy()