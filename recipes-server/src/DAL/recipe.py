#דף זה בונה את מחלקת מתכונים בתוך המסד נתונים
#יבוא המסד נתונים מתוך תיקית שAPP
from src.DAL.db_instance import db
#יבוא המחלקה האבסטרקטית שמטפלת בשמירה ובמספור
from src.DAL.base import BaseModel

#יצרתי טבלה של מתכונים
class Recipe(BaseModel):
    __tablename__ = 'recipes'

    #שם המתכון
    title = db.Column(db.String(120), nullable=False)
    #כרגע שמרתי כstring
    image_path = db.Column(db.String(255), nullable=False)
    #קישורים לתמונות המעובדות
    variation_paths = db.Column(db.String(255))
    #הוראות מתכון
    instructions = db.Column(db.Text)
    #מערך חומרים
    #relationship-זו לא עמודה רגילה אלא יש לכל אחד הרבה מרכיבים הוא מקבל:
    #IngredientEntry-שם המחלקה שאליה אנחנו מתחברים
    #backref-זה יוצר אוטומטית שדה הפוך בצד של IngredientEntry.
    ingredients = db.relationship('IngredientEntry', backref='recipe',cascade="all, delete-orphan")
    # id של המשתמש שהכלה את המתכון
    #db.ForeignKey('users.id')-הוא מקושר למשתמש
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    #איזה סוג המתכון חלבי, בשרי, פרווה
    type = db.Column(db.String(50))
    # זמן הכנה בדקות
    prep_time = db.Column(db.Integer, nullable=False, default=30)

#יצרתי טבלה של חומרים
class IngredientEntry(BaseModel):
    __tablename__ = 'ingredient_entries'
    #שם המוצר
    product = db.Column(db.String(120), nullable=False)
    #כמות
    amount = db.Column(db.Float, nullable=False)
    #באיזה כחי מדידה משתמשים
    unit = db.Column(db.String(50))
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)

