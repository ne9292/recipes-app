#דף לאתחול מבנה הנתונים

import os
from src.DAL.db_instance import db
from app import create_app
from src.DAL import User, Recipe, IngredientEntry
from werkzeug.security import generate_password_hash

# יצירת מופע האפליקציה (כדי לקשר אליו את ה-DB)
app = create_app()


def initialize_database():
    """ מבצע אתחול מלא למסד הנתונים: מחיקה, יצירה והוספת נתוני דוגמה. """
    db_path = os.path.join(os.path.dirname(__file__), "recipes.db")

    # 1. ניסיון מחיקת קובץ DB ישן
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("✅ קובץ בסיס הנתונים הישן נמחק.")
        except Exception:
            print("⚠️ הקובץ לא נמחק. מנסה לנקות טבלאות קיימות.")

    with app.app_context():
        # **התיקון:** ניקוי טבלאות קיימות לפני יצירתן מחדש
        db.drop_all()
        print("✅ טבלאות קיימות נוקו (drop_all).")

        # 2. יצירת טבלאות מחדש
        db.create_all()
        print("✅ בסיס הנתונים והטבלאות נוצרו מחדש!")

        # 3. הוספת משתמשי דוגמה
        hashed_password = generate_password_hash("123")  # עדיין נשמר ליתר בטחון, לא בשימוש ישיר

        # משתמש מנהל
        admin = User(email="admin@app.com", role="Admin", is_approved_uploader=True)
        admin.set_password("CHANGE_ME")  # 🟢 שימוש ב-set_password במקום פרמטר password

        # Uploader עם ID=2 (השתמשנו בו ב-app.py לסימולציה)
        uploader1 = User(email="uploader@app.com", role="Uploader", is_approved_uploader=True)
        uploader1.set_password("123")

        uploader2 = User(email="pending@app.com", role="Uploader", is_approved_uploader=False)
        uploader2.set_password("123")

        reader = User(email="reader@app.com", role="Reader", is_approved_uploader=False)
        reader.set_password("123")

        db.session.add_all([admin, uploader1, uploader2, reader])
        db.session.commit()
        print("✅ משתמשי דוגמה נוספו!")

        # 4. הוספת מתכוני דוגמה

        placeholder = "/static/images/uploads/Gemini_Generated_Image_ocuteqocuteqocut_40f76.png"

        # --- מתכון 1: פנקייקים ---
        recipe1 = Recipe(
            title="פנקייקים קלאסיים",
            image_path=placeholder,
            variation_paths="",
            instructions="ערבבו את הרכיבים. צקו למחבת חמה. הפכו.",
            type="Breakfast",
            prep_time=15,
            user_id=uploader1.id
        )
        db.session.add(recipe1)
        db.session.commit()

        # מרכיבי מתכון 1
        db.session.add_all([
            IngredientEntry(product="קמח", amount=1, unit="כוס", recipe=recipe1),
            IngredientEntry(product="ביצים", amount=2, unit="יחידות", recipe=recipe1),
            IngredientEntry(product="חלב", amount=1, unit="כוס", recipe=recipe1),
        ])

        # --- מתכון 2: רוטב עגבניות ---
        recipe2 = Recipe(
            title="רוטב עגבניות בסיסי",
            image_path=placeholder,
            variation_paths="",
            instructions="טגנו שום, הוסיפו עגבניות מרוסקות ובשלו.",
            type="Lunch/Dinner",
            prep_time=15,
            user_id=uploader1.id
        )
        db.session.add(recipe2)

        # מרכיבי מתכון 2
        db.session.add_all([
            IngredientEntry(product="עגבניות מרוסקות", amount=800, unit="גרם", recipe=recipe2),
            IngredientEntry(product="שום", amount=3, unit="שיניים", recipe=recipe2),
        ])

        db.session.commit()
        print("✅ מתכוני דוגמה נוספו!")

    print("\n✅ אתחול בסיס הנתונים הושלם. כעת ניתן להריץ את השרת (app.py) ולגשת ל-API.")


if __name__ == '__main__':
    initialize_database()
