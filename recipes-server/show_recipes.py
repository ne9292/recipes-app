#דף לאתחול מבנה הנתונים

import os
from src.DAL.db_instance import db
from app import create_app
import secrets
from src.DAL import User, Recipe, IngredientEntry, Category
from src.DAL.roles import Role
from src.config import Config

# יצירת מופע האפליקציה (כדי לקשר אליו את ה-DB)
app = create_app()
def initialize_database():
    answer = input("⚠️  פעולה זו מוחקת את כל הנתונים במסד (משתמשים, מתכונים, תגובות). להמשיך? הקלידי 'כן': ")
    if answer.strip() not in ('כן', 'yes'):
        print("בוטל.")
        return
    db_path = os.path.join(os.path.dirname(__file__), "recipes.db")

    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print("✅ קובץ בסיס הנתונים הישן נמחק.")
        except Exception:
            print("⚠️ הקובץ לא נמחק. מנסה לנקות טבלאות קיימות.")

    with app.app_context():
        db.drop_all()
        print("✅ טבלאות קיימות נוקו (drop_all).")

        db.create_all()
        print("✅ בסיס הנתונים והטבלאות נוצרו מחדש!")

        # --- משתמשי דוגמה ---
        # המנהל = המייל הראשון ב-ADMIN_EMAILS (מתחבר עם Google, בלי סיסמה ידועה)
        admin_email = sorted(Config.ADMIN_EMAILS)[0] if Config.ADMIN_EMAILS else 'admin@example.com'
        admin = User(email=admin_email, role=Role.ADMIN.value, is_approved_uploader=True)
        admin.set_password(secrets.token_urlsafe(24))

        uploader1 = User(email="uploader@app.com", role=Role.UPLOADER.value, is_approved_uploader=True)
        uploader1.set_password("123")

        uploader2 = User(email="pending@app.com", role=Role.UPLOADER.value, is_approved_uploader=False)
        uploader2.set_password("123")

        reader = User(email="reader@app.com", role=Role.READER.value, is_approved_uploader=False)
        reader.set_password("123")

        db.session.add_all([admin, uploader1, uploader2, reader])
        db.session.commit()
        print("✅ משתמשי דוגמה נוספו!")

        # --- קטגוריות דוגמה (חדש! חובה ליצור לפני המתכונים) ---
        cat_breakfast = Category(name="ארוחת בוקר", description="מתכונים לארוחת בוקר", photo="/static/default.jpg")
        cat_main = Category(name="מנות עיקריות", description="מנות עיקריות לארוחת צהריים/ערב", photo="/static/default.jpg")

        db.session.add_all([cat_breakfast, cat_main])
        db.session.commit()
        print("✅ קטגוריות דוגמה נוספו!")

        # --- מתכוני דוגמה ---
        placeholder = "/static/images/uploads/Gemini_Generated_Image_ocuteqocuteqocut_40f76.png"

        recipe1 = Recipe(
            title="פנקייקים קלאסיים",
            image_path=placeholder,
            variation_paths="",
            instructions="ערבבו את הרכיבים. צקו למחבת חמה. הפכו.",
            type="dairy",
            prep_time=15,
            category_id=cat_breakfast.id,   # 🟢 זה התיקון
            user_id=uploader1.id
        )
        db.session.add(recipe1)
        db.session.commit()

        db.session.add_all([
            IngredientEntry(product="קמח", amount=1, unit="כוס", recipe=recipe1),
            IngredientEntry(product="ביצים", amount=2, unit="יחידות", recipe=recipe1),
            IngredientEntry(product="חלב", amount=1, unit="כוס", recipe=recipe1),
        ])

        recipe2 = Recipe(
            title="רוטב עגבניות בסיסי",
            image_path=placeholder,
            variation_paths="",
            instructions="טגנו שום, הוסיפו עגבניות מרוסקות ובשלו.",
            type="parve",
            prep_time=15,
            category_id=cat_main.id,        # 🟢 זה התיקון
            user_id=uploader1.id
        )
        db.session.add(recipe2)

        db.session.add_all([
            IngredientEntry(product="עגבניות מרוסקות", amount=800, unit="גרם", recipe=recipe2),
            IngredientEntry(product="שום", amount=3, unit="שיניים", recipe=recipe2),
        ])

        db.session.commit()
        print("✅ מתכוני דוגמה נוספו!")

    print("\n✅ אתחול בסיס הנתונים הושלם. כעת ניתן להריץ את השרת (app.py) ולגשת ל-API.")

if __name__ == '__main__':
    initialize_database()
