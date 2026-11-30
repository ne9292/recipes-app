from src.DAL.db_instance import db
from src.DAL.base import BaseModel

# סוג כשרות של מתכון (אופציונלי)
KOSHER_TYPES = ('dairy', 'meat', 'parve')


class Recipe(BaseModel):
    __tablename__ = 'recipes'

    title = db.Column(db.String(120), nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    # נתיבי 3 הגרסאות המעובדות, מופרדים בפסיק
    variation_paths = db.Column(db.Text)
    instructions = db.Column(db.Text)
    # חלבי / בשרי / פרווה (ראו KOSHER_TYPES), או ריק אם לא צוין
    type = db.Column(db.String(20), nullable=True)
    prep_time = db.Column(db.Integer, nullable=False, default=30)
    views = db.Column(db.Integer, default=0, nullable=False)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)

    user = db.relationship('User', backref='recipes')
    category = db.relationship('Category', backref=db.backref('recipes', lazy=True))
    ingredients = db.relationship('IngredientEntry', backref='recipe', cascade="all, delete-orphan")
    likes = db.relationship('Like', backref='recipe', cascade="all, delete-orphan")
    favorites = db.relationship('Favorite', backref='recipe', cascade="all, delete-orphan")
    comments = db.relationship('Comment', backref='recipe', cascade="all, delete-orphan")

    @property
    def all_image_paths(self) -> list:
        variations = [p for p in (self.variation_paths or '').split(',') if p]
        return [self.image_path] + variations

    def to_dict(self, current_user_id=None):
        is_liked = any(l.user_id == current_user_id for l in self.likes) if current_user_id else False
        is_favorited = any(f.user_id == current_user_id for f in self.favorites) if current_user_id else False
        return {
            "id": self.id,
            "title": self.title,
            "image_path": self.image_path,
            "all_image_paths": self.all_image_paths,
            "instructions": self.instructions,
            "type": self.type if self.type in KOSHER_TYPES else None,
            "category_id": self.category_id,
            "category_name": self.category.name if self.category else None,
            "user_id": self.user_id,
            "prep_time": self.prep_time,
            "views": self.views or 0,
            "likes_count": len(self.likes),
            "is_liked": is_liked,
            "is_favorited": is_favorited,
            "author_name": self.user.username if self.user and self.user.username else "שף אנונימי",
            "ingredients": [
                {"product": ing.product, "amount": ing.amount, "unit": ing.unit}
                for ing in self.ingredients
            ]
        }
