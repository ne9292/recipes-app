import truststore
# אימות תעודות SSL מול מאגר התעודות של מערכת ההפעלה (ולא רק מול הרשימה של Python).
# נחוץ כשיש סינון תוכן (כמו NetFree) שמשתמש בתעודה משלו - בלי זה האימות מול Google נכשל.
truststore.inject_into_ssl()

from flask import Flask, request
import os
from flask_cors import CORS

from src.config import Config
from src.DAL.db_instance import db
from src.DAL.roles import Role

from src.routes.user_routes import user_bp
from src.routes.recipe_routes import main_bp
from src.routes.category_routes import category_bp
from src.routes.interaction_routes import interaction_bp
from src.routes.error_handlers import register_error_handlers

FULL_STATIC_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'static')


def _warn_if_no_admin():
    """ אין יותר משתמש מנהל ברירת מחדל - מנהלים מוגדרים רק דרך ADMIN_EMAILS """
    from src.DAL.user import User
    if not Config.ADMIN_EMAILS and not User.query.filter_by(role=Role.ADMIN.value).first():
        print("⚠️  אין מנהל במערכת. הוסיפי את המייל שלך ל-ADMIN_EMAILS בקובץ .env")


def _sync_admin_emails():
    """ משתמשים קיימים שהמייל שלהם ב-ADMIN_EMAILS מקבלים הרשאת מנהל """
    from src.DAL.user import User
    from src.BLL.google_auth_service import apply_admin_emails
    if not Config.ADMIN_EMAILS:
        return
    users = User.query.filter(db.func.lower(User.email).in_(Config.ADMIN_EMAILS)).all()
    for user in users:
        apply_admin_emails(user)
    db.session.commit()


def create_app(config_overrides: dict = None):
    Config.validate()
    app = Flask(__name__, static_folder=FULL_STATIC_PATH)
    app.config.from_object(Config)
    if config_overrides:
        app.config.update(config_overrides)

    if app.config['DEBUG']:
        @app.before_request
        def log_request():
            print(f"📨 {request.method} {request.path}")

    CORS(app, resources={r"/*": {"origins": app.config['CORS_ORIGINS']}}, supports_credentials=True)

    db.init_app(app)

    with app.app_context():
        # חובה לייבא את כל המודלים כדי ש-SQLAlchemy יכיר אותם
        from src.DAL.user import User  # noqa: F401
        from src.DAL.category import Category  # noqa: F401
        from src.DAL.recipe import Recipe  # noqa: F401
        from src.DAL.ingredient import IngredientEntry  # noqa: F401
        from src.DAL.interaction import Like, Favorite, Comment  # noqa: F401
        from src.DAL.schema import upgrade_schema

        db.create_all()
        upgrade_schema()
        _sync_admin_emails()
        _warn_if_no_admin()

    register_error_handlers(app)

    app.register_blueprint(user_bp, url_prefix='/user')
    app.register_blueprint(main_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(interaction_bp)

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=app.config['DEBUG'], host='127.0.0.1', port=5000)
