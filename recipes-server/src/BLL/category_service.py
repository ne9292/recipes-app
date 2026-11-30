from sqlalchemy import func
from werkzeug.datastructures import FileStorage

from src.DAL.db_instance import db
from src.DAL.category import Category
from src.DAL.recipe import Recipe
from src.BLL.errors import ValidationError, NotFoundError, ConflictError
from src.BLL.file_service import save_category_photo, delete_static_file


def _with_counts_query():
    """ קטגוריות + מספר המתכונים בכל אחת - בשאילתה אחת """
    return (db.session.query(Category, func.count(Recipe.id))
            .outerjoin(Recipe, Recipe.category_id == Category.id)
            .group_by(Category.id))


def _get_or_404(category_id: int) -> Category:
    category = db.session.get(Category, category_id)
    if not category:
        raise NotFoundError("קטגוריה לא נמצאה")
    return category


def _ensure_name_free(name: str, exclude_id: int = None):
    query = Category.query.filter(Category.name == name)
    if exclude_id:
        query = query.filter(Category.id != exclude_id)
    if query.first():
        raise ConflictError("כבר קיימת קטגוריה בשם הזה")


def _save_photo(file: FileStorage) -> str:
    try:
        return save_category_photo(file)
    except ValueError as e:
        raise ValidationError(str(e))


def list_categories() -> list:
    return [cat.to_dict(count) for cat, count in _with_counts_query().all()]


def get_category(category_id: int) -> dict:
    row = _with_counts_query().filter(Category.id == category_id).first()
    if not row:
        raise NotFoundError("קטגוריה לא נמצאה")
    cat, count = row
    return cat.to_dict(count)


def create_category(name: str, description: str, photo: FileStorage) -> Category:
    name = (name or '').strip()
    if not name or not photo or not photo.filename:
        raise ValidationError("שם קטגוריה ותמונה הם שדות חובה")
    _ensure_name_free(name)

    photo_path = _save_photo(photo)
    try:
        category = Category(name=name, description=description, photo=photo_path)
        db.session.add(category)
        db.session.commit()
    except Exception:
        db.session.rollback()
        delete_static_file(photo_path)
        raise
    return category


def update_category(category_id: int, name: str = None, description: str = None,
                    photo: FileStorage = None) -> dict:
    category = _get_or_404(category_id)
    name = (name or '').strip() or None
    if name:
        _ensure_name_free(name, exclude_id=category_id)

    new_photo_path = _save_photo(photo) if photo and photo.filename else None
    old_photo_path = category.photo

    if name:
        category.name = name
    if description is not None:
        category.description = description
    if new_photo_path:
        category.photo = new_photo_path

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        delete_static_file(new_photo_path)
        raise

    # אם הוחלפה תמונה - מוחקים את הישנה מהדיסק
    if new_photo_path and old_photo_path and old_photo_path != new_photo_path:
        delete_static_file(old_photo_path)

    return get_category(category_id)


def delete_category(category_id: int) -> None:
    category = _get_or_404(category_id)

    # חוסמים מחיקה אם יש מתכונים בקטגוריה
    recipe_count = Recipe.query.filter_by(category_id=category_id).count()
    if recipe_count:
        raise ValidationError(
            f"לא ניתן למחוק קטגוריה שיש בה {recipe_count} מתכונים. "
            f"יש למחוק/להעביר את המתכונים קודם."
        )

    photo_path = category.photo
    db.session.delete(category)
    db.session.commit()
    delete_static_file(photo_path)
