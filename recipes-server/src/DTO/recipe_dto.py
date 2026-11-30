from dataclasses import dataclass
from typing import List
from src.DTO.ingredient_dto import IngredientDTO

@dataclass
class RecipeDTO:
    id: int
    title: str
    image_path: str               # התמונה המקורית
    variation_paths: List[str]    # רשימת תמונות מעובדות
    instructions: str
    type: str                     # Dairy / Meat / Parve
    category: str                 #עוגות- עוגיות/ דגים/ עקרי/ קינוחים
    ingredients: List[IngredientDTO]  # רשימת רכיבים
    user_id: int                  # המזהה של המשתמש שהעלה את המתכון
    prep_time: int