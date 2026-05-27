from flask import Blueprint, request, jsonify
from src.DAL.user import User
from src.DAL.db_instance import db
from src.BLL.token_service import generate_token, get_user_id_from_request

user_bp = Blueprint("user_bp", __name__)


@user_bp.route('/register', methods=['POST'])
def register_user():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    if not email or not password:
        return jsonify({"error": "חסרים פרטים"}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "משתמש כבר קיים"}), 409
    user = User(email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"message": "משתמש נוצר בהצלחה"}), 201


@user_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "מייל או סיסמה שגויים"}), 401
    return jsonify({
        "message": "התחברת בהצלחה",
        "token": generate_token(user.id),
        "role": user.role
    }), 200


@user_bp.route('/approve_uploader', methods=["POST"])
def approve_uploader():
    admin_id = get_user_id_from_request()
    if not admin_id:
        return jsonify({"error": "נדרש אימות"}), 401
    admin_user = User.query.get(admin_id)
    if not admin_user:
        return jsonify({"error": "המנהל לא נמצא במסד הנתונים"}), 404
    if admin_user.role.lower() != "admin":
        return jsonify({"error": "אין הרשאה. פעולה מותרת רק למנהל"}), 403

    data = request.get_json()
    user_id_to_approve = data.get("user_id")
    if not user_id_to_approve:
        return jsonify({"error": "חסר user_id לאישור"}), 400
    user_to_approve = User.query.get(user_id_to_approve)
    if not user_to_approve:
        return jsonify({"error": "המשתמש לא נמצא במסד הנתונים"}), 404

    user_to_approve.is_approved_uploader = True
    user_to_approve.role = "uploader"
    user_to_approve.pending_promotion = False
    db.session.commit()
    return jsonify({
        "message": f"המשתמש {user_to_approve.email} אושר להיות מורשה להעלות מתכונים."
    }), 200


@user_bp.route('/request_for_promotion', methods=["POST"])
def request_for_promotion():
    user_id = get_user_id_from_request()
    if not user_id:
        return jsonify({"error": "נדרש אימות"}), 401
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "משתמש לא נמצא"}), 404
    if user.is_approved_uploader and user.role.lower() == "uploader":
        return jsonify({"error": "המשתמש כבר מורשה להעלות מתכונים"}), 400
    if user.pending_promotion:
        return jsonify({"error": "בקשתך כבר ממתינה לאישור מנהל"}), 400
    user.pending_promotion = True
    db.session.commit()
    return jsonify({
        "message": "בקשת הקידום נשלחה בהצלחה. ממתין לאישור מנהל."
    }), 200


@user_bp.route('/all_users', methods=['GET'])
def get_all_users():
    admin_id = get_user_id_from_request()
    if not admin_id:
        return jsonify({"error": "נדרש אימות"}), 401
    admin_user = User.query.get(admin_id)
    if not admin_user or admin_user.role.lower() != "admin":
        return jsonify({"error": "אין הרשאת מנהל לצפייה ברשימת המשתמשים"}), 403
    users = User.query.all()
    users_list = [
        {"id": u.id, "email": u.email, "role": u.role,
         "is_approved_uploader": u.is_approved_uploader,
         "pending_promotion": u.pending_promotion}
        for u in users
    ]
    return jsonify(users_list), 200
