import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException, RequestEntityTooLarge
from src.BLL.errors import AppError
from src.DAL.db_instance import db

logger = logging.getLogger(__name__)

_HEBREW_HTTP_MESSAGES = {
    400: "בקשה לא תקינה",
    401: "נדרש אימות",
    403: "אין הרשאה",
    404: "הכתובת לא נמצאה",
    405: "פעולה לא נתמכת",
}


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(e: AppError):
        db.session.rollback()
        return jsonify({"error": e.message}), e.status_code

    @app.errorhandler(RequestEntityTooLarge)
    def handle_too_large(e):
        mb = app.config.get('MAX_CONTENT_LENGTH', 0) // (1024 * 1024)
        return jsonify({"error": f"הקובץ גדול מדי (מקסימום {mb}MB)"}), 413

    @app.errorhandler(HTTPException)
    def handle_http_error(e: HTTPException):
        return jsonify({"error": _HEBREW_HTTP_MESSAGES.get(e.code, e.name)}), e.code

    @app.errorhandler(Exception)
    def handle_unexpected(e: Exception):
        db.session.rollback()
        logger.exception("Unhandled error")
        return jsonify({"error": "שגיאת שרת פנימית"}), 500
