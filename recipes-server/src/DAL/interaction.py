from src.DAL.db_instance import db
from src.DAL.base import BaseModel
from datetime import datetime


# מודל לייקים
class Like(BaseModel):
    __tablename__ = 'likes'
    __table_args__ = (db.UniqueConstraint('user_id', 'recipe_id', name='uq_likes_user_recipe'),)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)


# מודל מועדפים (שמירת מתכון אישית)
class Favorite(BaseModel):
    __tablename__ = 'favorites'
    __table_args__ = (db.UniqueConstraint('user_id', 'recipe_id', name='uq_favorites_user_recipe'),)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    date_saved = db.Column(db.DateTime, default=datetime.utcnow)


# מודל תגובות ושאלות
class Comment(BaseModel):
    __tablename__ = 'comments'
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    text = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)

    # השדה הזה מאפשר להגיב לתגובה אחרת (למשל, בעל המתכון עונה לשאלה)
    parent_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True)
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side='Comment.id'),
                              cascade="all, delete-orphan")