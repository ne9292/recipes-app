from flask import Blueprint, request, jsonify
from src.config import Config
from src.DAL.user import User
from src.BLL import user_service
from src.BLL.token_service import generate_token
from src.BLL.google_auth_service import login_with_google
from src.BLL.auth_decorators import login_required, admin_required, get_current_user

user_bp = Blueprint("user_bp", __name__)


def _login_response(user: User):
    return jsonify({
        "message": "התחברת בהצלחה",
        "token": generate_token(user.id),
        "role": user.role,
        "user_id": user.id,
    }), 200


@user_bp.route('/register', methods=['POST'])
def register_user():
    data = request.get_json(silent=True) or {}
    user_service.register(data.get("email"), data.get("password"), data.get("username"))
    return jsonify({"message": "משתמש נוצר בהצלחה"}), 201


@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    return _login_response(user_service.authenticate(data.get("email"), data.get("password")))


# התחברות עם Google: הלקוח שולח את ה-ID token שקיבל מ-Google
@user_bp.route("/google", methods=["POST"])
def login_google():
    data = request.get_json(silent=True) or {}
    return _login_response(login_with_google(data.get("credential")))


# הגדרות ציבוריות ללקוח (ה-Client ID מוגדר במקום אחד בלבד - ב-.env של השרת)
@user_bp.route("/auth-config", methods=["GET"])
def auth_config():
    return jsonify({"google_client_id": Config.GOOGLE_CLIENT_ID or None}), 200


# פרטי המשתמש המחובר - הלקוח מרענן דרכו את התפקיד (למשל אחרי שמנהל אישר אותו)
@user_bp.route('/me', methods=['GET'])
@login_required
def get_me():
    return jsonify(get_current_user().to_public_dict()), 200


@user_bp.route('/request_for_promotion', methods=["POST"])
@login_required
def request_for_promotion():
    user_service.request_promotion(get_current_user())
    return jsonify({"message": "הבקשה נשלחה! מנהל יאשר אותה בקרוב."}), 200


@user_bp.route('/approve_uploader', methods=["POST"])
@admin_required
def approve_uploader():
    data = request.get_json(silent=True) or {}
    user = user_service.approve_uploader(data.get("user_id"))
    return jsonify({"message": f"{user.username or user.email} יכול/ה עכשיו לשתף מתכונים."}), 200


@user_bp.route('/all_users', methods=['GET'])
@admin_required
def get_all_users():
    return jsonify(user_service.list_users()), 200
