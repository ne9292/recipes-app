from src.DAL.db_instance import db
from src.DAL.base import BaseModel

DEFAULT_CATEGORY_PHOTO = '/static/default.jpg'


class Category(BaseModel):
    __tablename__ = 'categories'

    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.String(255), nullable=True)
    photo = db.Column(db.String(255), nullable=True)

    # הקשר ההפוך (recipes) מוגדר ב-Recipe דרך backref

    def to_dict(self, recipe_count: int = 0) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description or '',
            "photo": self.photo or DEFAULT_CATEGORY_PHOTO,
            "count": recipe_count,
        }
