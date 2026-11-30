"""
לייקים, מועדפים ותגובות.
"""
from sqlalchemy.exc import IntegrityError

from src.DAL.db_instance import db
from src.DAL.interaction import Like, Favorite, Comment
from src.DAL.recipe import Recipe
from src.DAL.user import User
from src.BLL.errors import ValidationError, NotFoundError, ForbiddenError

MAX_COMMENT_LENGTH = 2000


def _get_recipe_or_404(recipe_id: int) -> Recipe:
    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        raise NotFoundError("המתכון לא נמצא")
    return recipe


def _toggle(model, user_id: int, recipe_id: int) -> bool:
    """
    מוסיף רשומה אם לא קיימת, מוחק אם קיימת. מחזיר True אם הרשומה קיימת בסוף.
    בלחיצה כפולה מהירה האינדקס הייחודי דוחה את ההוספה השנייה - והרשומה כבר קיימת,
    שזו התוצאה הנכונה.
    """
    existing = model.query.filter_by(user_id=user_id, recipe_id=recipe_id).first()
    if existing:
        db.session.delete(existing)
        db.session.commit()
        return False
    try:
        db.session.add(model(user_id=user_id, recipe_id=recipe_id))
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
    return True


# ─── לייקים ומועדפים ──────────────────────────────────────────

def toggle_like(user: User, recipe_id: int) -> dict:
    _get_recipe_or_404(recipe_id)
    liked = _toggle(Like, user.id, recipe_id)
    likes_count = Like.query.filter_by(recipe_id=recipe_id).count()
    return {"status": "liked" if liked else "unliked", "likes_count": likes_count}


def toggle_favorite(user: User, recipe_id: int) -> dict:
    _get_recipe_or_404(recipe_id)
    if _toggle(Favorite, user.id, recipe_id):
        return {"status": "saved", "message": "נשמר במועדפים"}
    return {"status": "removed", "message": "הוסר מהמועדפים"}


# ─── תגובות ───────────────────────────────────────────────────

def add_comment(user: User, recipe_id: int, text: str, parent_id: int = None) -> Comment:
    """ תגובה חדשה, או תשובה לתגובה קיימת (parent_id) - תשובות רק לבעל המתכון """
    text = (text or '').strip()
    if not text:
        raise ValidationError("טקסט התגובה חסר")
    if len(text) > MAX_COMMENT_LENGTH:
        raise ValidationError(f"התגובה ארוכה מדי (עד {MAX_COMMENT_LENGTH} תווים)")

    recipe = _get_recipe_or_404(recipe_id)

    if parent_id:
        if recipe.user_id != user.id:
            raise ForbiddenError("רק בעל המתכון מורשה לענות לשאלות ותגובות")
        parent = db.session.get(Comment, parent_id)
        if not parent or parent.recipe_id != recipe_id:
            raise NotFoundError("התגובה שאליה עונים לא נמצאה")

    comment = Comment(user_id=user.id, recipe_id=recipe_id, text=text, parent_id=parent_id or None)
    db.session.add(comment)
    db.session.commit()
    return comment


def list_comments(recipe_id: int) -> list:
    """ כל התגובות של מתכון (מהישנה לחדשה) עם שם הכותב - בשאילתה אחת """
    rows = (db.session.query(Comment, User.username)
            .outerjoin(User, User.id == Comment.user_id)
            .filter(Comment.recipe_id == recipe_id)
            .order_by(Comment.date_posted.asc())
            .all())
    return [{
        "id": c.id,
        "user_id": c.user_id,
        "author_name": username or "משתמש",
        "text": c.text,
        "date_posted": c.date_posted.isoformat() if c.date_posted else None,
        "parent_id": c.parent_id,
    } for c, username in rows]


def delete_comment(user: User, comment_id: int) -> None:
    """ מותר למנהל, לכותב התגובה או לבעל המתכון """
    comment = db.session.get(Comment, comment_id)
    if not comment:
        raise NotFoundError("תגובה לא נמצאה")
    recipe = db.session.get(Recipe, comment.recipe_id)
    is_recipe_owner = recipe is not None and recipe.user_id == user.id
    if not (user.is_admin or comment.user_id == user.id or is_recipe_owner):
        raise ForbiddenError("אינך מורשה למחוק תגובה זו")
    db.session.delete(comment)
    db.session.commit()
