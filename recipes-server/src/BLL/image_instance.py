
import os
import re
import uuid
from PIL import Image
from typing import List, Any
# ייבוא זה חשוב עבור הפונקציה החדשה save_and_process_image
from werkzeug.datastructures import FileStorage
from src.BLL.file_service import get_image_extension, make_safe_filename

# ======================================================================
# הגדרות התיקיות
# ======================================================================
# נתיב הבסיס של האפליקציה (שני שלבים אחורה מה-BLL)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

#  השם של תיקיית הקבצים הסטטיים
STATIC_FOLDER_NAME = 'static'
#יצירה של תקיית תמונות בתוך תקיית סטטי
STATIC_FOLDER = os.path.join(BASE_DIR, STATIC_FOLDER_NAME, 'images')
#יצירת עוד שתי תקיות בתוך התמונות
# הנתיבים המלאים בדיסק (לצורך שמירה)
UPLOAD_FOLDER_FULL_PATH = os.path.join(STATIC_FOLDER, 'uploads')
PROCESSED_FOLDER_FULL_PATH = os.path.join(STATIC_FOLDER, 'processed')

# מודא שהתיקיות קיימות
os.makedirs(UPLOAD_FOLDER_FULL_PATH, exist_ok=True)
os.makedirs(PROCESSED_FOLDER_FULL_PATH, exist_ok=True)


# ----------------------------------------------------------------------
# פונקציות עזר
# ----------------------------------------------------------------------

def get_relative_path(full_path: str) -> str:
    """ ממיר נתיב מלא של מערכת הפעלה לנתיב יחסי עבור ה-Web (שמתחיל ב-/static/). """
    # מחפש את האינדקס של התיקייה 'static' וחותך את הנתיב משם.
    try:
        # מחפש את static ומחזיר את הנתיב ממנו והלאה
        parts = full_path.split(os.sep)
        static_idx = parts.index(STATIC_FOLDER_NAME)
        return "/".join(parts[static_idx:])
    except (ValueError, IndexError):
        return full_path


# ----------------------------------------------------------------------
# לוגיקת עיבוד תמונה פנימית
# ----------------------------------------------------------------------

def process_image(img_path_full: str) -> List[str]:
    """
    מייצר 3 גרסאות מעובדות של תמונה ושומר אותן.
    :param img_path_full: הנתיב המלא (מערכת הפעלה) לקובץ המקורי שנשמר.
    :return: רשימת הנתיבים המלאים (מערכת הפעלה) של שלוש התמונות המעובדות.
    """
    processed_paths = []

    try:
        original_img = Image.open(img_path_full)
        if original_img.mode not in ('RGB', 'L'):
            original_img = original_img.convert('RGB')
        base_name = os.path.splitext(os.path.basename(img_path_full))[0]

        # 1. שחור-לבן (Black & White)
        bw_img = original_img.convert('L')
        bw_filename = f"{base_name}_bw.jpg"
        bw_path = os.path.join(PROCESSED_FOLDER_FULL_PATH, bw_filename)
        bw_img.save(bw_path)
        processed_paths.append(bw_path)

        # 2. מסובב 90 מעלות (Rotated 90 degrees)
        rotated_img = original_img.rotate(90, expand=True)
        rotated_filename = f"{base_name}_rotated.jpg"
        rotated_path = os.path.join(PROCESSED_FOLDER_FULL_PATH, rotated_filename)
        rotated_img.save(rotated_path)
        processed_paths.append(rotated_path)

        # 3. היפוך אופקי (Horizontal Flip)
        flipped_img = original_img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        flipped_filename = f"{base_name}_flipped.jpg"
        flipped_path = os.path.join(PROCESSED_FOLDER_FULL_PATH, flipped_filename)
        flipped_img.save(flipped_path)
        processed_paths.append(flipped_path)

    except Exception as e:
        print(f"שגיאה בעיבוד תמונה: {e}")
        return []

    return processed_paths


# ----------------------------------------------------------------------
# הפונקציה המרכזית
# ----------------------------------------------------------------------

def save_and_process_image(image_file: FileStorage) -> dict:
    """
    שומרת את התמונה המקורית, מעבדת 3 גרסאות, ומחזירה את כל 4 הנתיבים היחסיים (Web Paths).
    """
    # 1. סיומת מותרת בלבד + שם בטוח וייחודי (זורק ValueError על קובץ לא נתמך)
    ext = get_image_extension(image_file)
    unique_filename = make_safe_filename(image_file.filename, ext)

    # 2. שמירה פיזית של הקובץ המקורי לדיסק
    original_path_full = os.path.join(UPLOAD_FOLDER_FULL_PATH, unique_filename)
    image_file.save(original_path_full)

    # 3. עיבוד התמונה (יצירת 3 הגרסאות הנוספות)
    processed_paths_full = process_image(original_path_full)

    # 4. המרת נתיבים מלאים לנתיבי Web (עם סלאש מוביל)
    # אנחנו מוסיפים '/' בהתחלה כדי שהנתיב יהיה אבסולוטי עבור ה-Frontend
    original_path_web = '/' + get_relative_path(original_path_full).lstrip('/')
    processed_paths_web = ['/' + get_relative_path(p).lstrip('/') for p in processed_paths_full]

    return {
        "original_path_web": original_path_web,
        "processed_paths_web": processed_paths_web
    }