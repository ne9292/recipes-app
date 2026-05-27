from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from flask import current_app, request

_TOKEN_MAX_AGE = 86400  # 24 hours


def generate_token(user_id: int) -> str:
    s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
    return s.dumps(user_id)


def get_user_id_from_request():
    auth_header = request.headers.get('Authorization', '')
    if not auth_header.startswith('Bearer '):
        return None
    token = auth_header[7:]
    try:
        s = URLSafeTimedSerializer(current_app.config['SECRET_KEY'])
        return s.loads(token, max_age=_TOKEN_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None
