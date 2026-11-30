"""
לוגיקה עסקית של מתכונים: חיפוש, יצירה, עריכה, מחיקה ומועדפים.
זורק שגיאות מ-src.BLL.errors; הראוטים רק מעבירים קלט ומחזירים JSON.
"""
import logging
from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload
from werkzeug.datastructures import FileStorage

from src.DAL.db_instance import db
from src.DAL.recipe import Recipe, KOSHER_TYPES
from src.DAL.ingredient import IngredientEntry
from src.DAL.category import Category
from src.DAL.interaction import Like, Favorite
from src.DAL.user import User
from src.BLL.errors import ValidationError, NotFoundError
from src.BLL.auth_decorators import AuthorizationService
from src.BLL.image_instance import save_and_process_image
from src.BLL.file_service import delete_static_file

logger = logging.getLogger(__name__)

SORT_OPTIONS = ('', 'time', 'views', 'likes')
MAX_TITLE_LENGTH = 120


def _eager_query():
    """ טוען מראש את כל מה ש-to_dict צריך, במקום שאילתה נפרדת לכל מתכון (N+1) """
    return Recipe.query.options(
        joinedload(Recipe.user), joinedload(Recipe.category),
        selectinload(Recipe.ingredients), selectinload(Recipe.likes), selectinload(Recipe.favorites),
    )


def _get_or_404(recipe_id: int) -> Recipe:
    recipe = db.session.get(Recipe, recipe_id)
    if not recipe:
        raise NotFoundError("מתכון לא נמצא")
    return recipe


# ─── אימות קלט ────────────────────────────────────────────────

def _clean_ingredients(raw) -> list:
    if not isinstance(raw, list):
        raise ValidationError("רשימת הרכיבים לא תקינה")
    cleaned = []
    for ing in raw:
        if not isinstance(ing, dict):
            raise ValidationError("רשימת הרכיבים לא תקינה")
        product = (ing.get('product') or '').strip()
        if not product:
            continue  # שורה ריקה בטופס - מדלגים
        try:
            amount = float(ing.get('amount'))
            if amount <= 0:
                raise ValueError()
        except (TypeError, ValueError):
            raise ValidationError(f"כמות לא תקינה לרכיב '{product}'")
        cleaned.append({"product": product[:120], "amount": amount, "unit": (ing.get('unit') or '').strip()[:50]})
    return cleaned


def _clean_recipe_data(data: dict, partial: bool) -> dict:
    """
    מנקה ומאמת את נתוני המתכון.
    partial=True (עריכה): בודק רק שדות שנשלחו.
    """
    if not isinstance(data, dict):
        raise ValidationError("נתוני המתכון לא תקינים")
    out = {}

    if 'title' in data or not partial:
        title = (data.get('title') or '').strip()
        if not title:
            raise ValidationError("נא להזין שם למתכון")
        if len(title) > MAX_TITLE_LENGTH:
            raise ValidationError(f"שם המתכון ארוך מדי (עד {MAX_TITLE_LENGTH} תווים)")
        out['title'] = title

    if 'instructions' in data or not partial:
        instructions = (data.get('instructions') or '').strip()
        if not instructions:
            raise ValidationError("נא להזין הוראות הכנה")
        out['instructions'] = instructions

    if 'category_id' in data or not partial:
        try:
            category_id = int(data.get('category_id'))
        except (TypeError, ValueError):
            raise ValidationError("נא לבחור קטגוריה")
        if not db.session.get(Category, category_id):
            raise NotFoundError("קטגוריה לא נמצאה")
        out['category_id'] = category_id

    if 'prep_time' in data or not partial:
        raw_time = data.get('prep_time')
        try:
            prep_time = int(raw_time) if raw_time not in (None, '') else 30
            if prep_time <= 0:
                raise ValueError()
        except (TypeError, ValueError):
            raise ValidationError("זמן הכנה חייב להיות מספר חיובי")
        out['prep_time'] = prep_time

    if 'type' in data:
        kosher = data.get('type') or None
        if kosher is not None and kosher not in KOSHER_TYPES:
            raise ValidationError("סוג מתכון לא תקין (חלבי / בשרי / פרווה)")
        out['type'] = kosher

    if 'ingredients' in data or not partial:
        out['ingredients'] = _clean_ingredients(data.get('ingredients') or [])

    return out


def _save_image(image_file: FileStorage) -> tuple:
    try:
        paths = save_and_process_image(image_file)
    except ValueError as e:
        raise ValidationError(str(e))
    return paths["original_path_web"], paths["processed_paths_web"]


def _replace_ingredients(recipe: Recipe, ingredients: list) -> None:
    recipe.ingredients.clear()
    for ing in ingredients:
        recipe.ingredients.append(IngredientEntry(**ing))


# ─── שאילתות ──────────────────────────────────────────────────

def list_recipes(category_id: int = None, kosher_type: str = None, ingredients: list = None,
                 sort: str = '', current_user_id: int = None) -> list:
    query = _eager_query()

    if category_id:
        query = query.filter(Recipe.category_id == category_id)

    if kosher_type in KOSHER_TYPES:
        query = query.filter(Recipe.type == kosher_type)

    if ingredients:
        # התאמה חלקית: "ביצ" ימצא גם "ביצים" וגם "ביצה"
        conditions = [IngredientEntry.product.ilike(f"%{term}%") for term in ingredients]
        matching_ids = db.session.query(IngredientEntry.recipe_id).filter(or_(*conditions))
        query = query.filter(Recipe.id.in_(matching_ids))

    if sort == 'time':
        query = query.order_by(Recipe.prep_time.asc(), Recipe.id.desc())
    elif sort == 'views':
        query = query.order_by(Recipe.views.desc(), Recipe.id.desc())
    elif sort == 'likes':
        likes_count = (db.session.query(Like.recipe_id, func.count(Like.id).label('n'))
                       .group_by(Like.recipe_id).subquery())
        query = (query.outerjoin(likes_count, likes_count.c.recipe_id == Recipe.id)
                 .order_by(func.coalesce(likes_count.c.n, 0).desc(), Recipe.id.desc()))
    else:
        query = query.order_by(Recipe.id.desc())  # ברירת מחדל: החדשים קודם

    return [r.to_dict(current_user_id) for r in query.all()]


def get_recipe(recipe_id: int, current_user_id: int = None, count_view: bool = True) -> dict:
    recipe = _get_or_404(recipe_id)
    if count_view:
        recipe.views = (recipe.views or 0) + 1
        db.session.commit()
    return recipe.to_dict(current_user_id)


def list_favorites(user: User) -> list:
    recipes = (_eager_query()
               .join(Favorite, Favorite.recipe_id == Recipe.id)
               .filter(Favorite.user_id == user.id)
               .order_by(Favorite.date_saved.desc())
               .all())
    return [r.to_dict(user.id) for r in recipes]


# ─── שינויים ──────────────────────────────────────────────────

def create_recipe(user: User, data: dict, image_file: FileStorage) -> dict:
    AuthorizationService.require_uploader(user)
    clean = _clean_recipe_data(data, partial=False)
    if not image_file or not image_file.filename:
        raise ValidationError("נא לבחור תמונה למתכון")

    original, variations = _save_image(image_file)
    try:
        recipe = Recipe(
            title=clean['title'],
            instructions=clean['instructions'],
            category_id=clean['category_id'],
            prep_time=clean['prep_time'],
            type=clean.get('type'),
            image_path=original,
            variation_paths=','.join(variations),
            user_id=user.id,
        )
        _replace_ingredients(recipe, clean['ingredients'])
        db.session.add(recipe)
        db.session.commit()
    except Exception:
        db.session.rollback()
        for path in [original, *variations]:
            delete_static_file(path)
        raise
    return recipe.to_dict(user.id)


def update_recipe(user: User, recipe_id: int, data: dict, image_file: FileStorage = None) -> dict:
    recipe = _get_or_404(recipe_id)
    AuthorizationService.require_admin_or_owner(user, recipe.user_id, "עריכת מתכון")
    clean = _clean_recipe_data(data, partial=True)

    old_images = None
    if image_file and image_file.filename:
        old_images = recipe.all_image_paths
        original, variations = _save_image(image_file)
        recipe.image_path = original
        recipe.variation_paths = ','.join(variations)

    for field in ('title', 'instructions', 'category_id', 'prep_time', 'type'):
        if field in clean:
            setattr(recipe, field, clean[field])
    if 'ingredients' in clean:
        _replace_ingredients(recipe, clean['ingredients'])

    db.session.commit()

    # התמונה הוחלפה - מוחקים את הישנות רק אחרי שהשמירה הצליחה
    if old_images:
        for path in old_images:
            delete_static_file(path)

    return recipe.to_dict(user.id)


def delete_recipe(user: User, recipe_id: int) -> None:
    recipe = _get_or_404(recipe_id)
    AuthorizationService.require_admin_or_owner(user, recipe.user_id, "מחיקת מתכון")
    image_paths = recipe.all_image_paths
    db.session.delete(recipe)
    db.session.commit()
    for path in image_paths:
        delete_static_file(path)
