"""
שמירה ומחיקה בטוחה של קבצים שהמשתמשים מעלים.
כל שמות הקבצים נבנים כאן - אף פעם לא משתמשים ישירות בשם שהגיע מהדפדפן.
"""
import os
import re
import uuid
import logging
from flask import current_app
from werkzeug.datastructures import FileStorage
from PIL import Image

logger = logging.getLogger(__name__)

ALLOWED_IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.webp'}


def get_image_extension(file: FileStorage) -> str:
    """ מחזיר סיומת מותרת (באותיות קטנות) או זורק ValueError """
    ext = os.path.splitext(file.filename or '')[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("סוג קובץ לא נתמך. מותר: jpg, png, gif, webp")
    # בדיקה שהתוכן באמת תמונה (ולא רק שהסיומת נראית כמו תמונה)
    try:
        Image.open(file.stream).verify()
    except Exception:
        raise ValueError("הקובץ אינו תמונה תקינה")
    finally:
        file.stream.seek(0)
    return ext


def make_safe_filename(original_name: str, ext: str, prefix: str = '') -> str:
    """
    בונה שם קובץ בטוח וייחודי: משאיר רק אותיות/ספרות/קו תחתון (כולל עברית),
    כך שאין אפשרות ל-'../' או לתווים מיוחדים, ומוסיף מזהה ייחודי כדי שלא תהיה דריסה.
    """
    base = os.path.splitext(os.path.basename(original_name or ''))[0]
    base = re.sub(r'[^\w\s-]', '', base).strip()
    base = re.sub(r'[-\s]+', '_', base)[:50] or 'image'
    return f"{prefix}{base}_{uuid.uuid4().hex[:8]}{ext}"


def save_category_photo(file: FileStorage) -> str:
    """ שומר תמונת קטגוריה ומחזיר את נתיב ה-web שלה """
    ext = get_image_extension(file)
    upload_dir = os.path.join(current_app.static_folder, 'uploads', 'categories')
    os.makedirs(upload_dir, exist_ok=True)
    filename = make_safe_filename(file.filename, ext, prefix='cat_')
    file.save(os.path.join(upload_dir, filename))
    return f"/static/uploads/categories/{filename}"


def delete_static_file(web_path: str) -> None:
    """ מוחק קובץ לפי נתיב web (למשל /static/uploads/x.jpg). לא מוחק שום דבר מחוץ לתיקיית static. """
    if not web_path:
        return
    static_root = os.path.realpath(current_app.static_folder)
    clean_path = web_path.lstrip('/')
    if clean_path.startswith('static/'):
        clean_path = clean_path[len('static/'):]
    full_path = os.path.realpath(os.path.join(static_root, clean_path))

    if os.path.commonpath([static_root, full_path]) != static_root:
        logger.warning("Refusing to delete file outside static folder: %s", web_path)
        return
    if full_path.endswith('default.jpg'):
        return  # תמונת ברירת מחדל משותפת
    try:
        if os.path.isfile(full_path):
            os.remove(full_path)
    except OSError as e:
        logger.error("Error deleting file %s: %s", full_path, e)
