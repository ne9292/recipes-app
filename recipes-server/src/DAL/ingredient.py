from src.DAL.db_instance import db
from src.DAL.base import BaseModel


class IngredientEntry(BaseModel):
    __tablename__ = 'ingredient_entries'

    product = db.Column(db.String(120), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(50))
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
