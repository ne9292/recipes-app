"""
עדכוני סכמה קטנים למסד קיים (db.create_all לא משנה טבלאות שכבר קיימות).
כל פעולה כאן אידמפוטנטית - בטוח להריץ בכל עליית שרת.
"""
from sqlalchemy import event, text
from sqlalchemy.engine import Engine
from src.DAL.db_instance import db


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """ SQLite לא אוכף Foreign Keys כברירת מחדל - מפעילים בכל חיבור """
    if dbapi_connection.__class__.__module__.startswith('sqlite3'):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def upgrade_schema():
    with db.engine.begin() as conn:
        # 1. תפקידים תמיד באותיות קטנות
        conn.execute(text("UPDATE users SET role = lower(role) WHERE role != lower(role)"))
        conn.execute(text("UPDATE users SET role = 'reader' WHERE role IS NULL"))

        # 2. סוג מתכון = חלבי / בשרי / פרווה בלבד. ערכים ישנים (שם הקטגוריה) מתאפסים
        conn.execute(text(
            "UPDATE recipes SET type = NULL "
            "WHERE type IS NOT NULL AND type NOT IN ('dairy', 'meat', 'parve')"
        ))

        # 3. לייק / מועדף אחד בלבד לכל משתמש+מתכון: מנקים כפילויות ואז יוצרים אינדקס ייחודי
        for table in ('likes', 'favorites'):
            conn.execute(text(
                f"DELETE FROM {table} WHERE id NOT IN "
                f"(SELECT MIN(id) FROM {table} GROUP BY user_id, recipe_id)"
            ))
            conn.execute(text(
                f"CREATE UNIQUE INDEX IF NOT EXISTS uq_{table}_user_recipe "
                f"ON {table} (user_id, recipe_id)"
            ))
