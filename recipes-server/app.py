#דף זה יוצר את השרת ומחבר למסד נתונים שלנו
from flask import Flask
import os
from src.DAL.db_instance import db
from src.routes.recipe_routes import main_bp
from src.routes.user_routes import user_bp

#יצירת תקיה של התמוננות
FULL_STATIC_PATH = os.path.join(os.path.dirname(__file__), 'static')
#יוצר את השרת
def create_app():
    # הגדרות מסד נתונים
    app = Flask(__name__, static_folder=FULL_STATIC_PATH)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///recipes.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    #מחבר למסד
    db.init_app(app)

    # קולט את הניתובים
    # רישום ה־Blueprint
    app.register_blueprint(main_bp)
    app.register_blueprint(user_bp, url_prefix='/user')

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
