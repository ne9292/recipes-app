from sqlalchemy.orm import joinedload
from src.DAL import Recipe
from typing import List, Dict, Any


def search_recipes_by_ingredients(user_ingredients: List[str]) -> List[Dict[str, Any]]:
    if not user_ingredients:
        return []

    user_ingredients_set = {ing.strip().lower() for ing in user_ingredients}
    all_recipes = Recipe.query.options(joinedload(Recipe.ingredients)).all()

    results = []
    for recipe in all_recipes:
        recipe_ingredients = recipe.ingredients
        if not recipe_ingredients:
            continue

        ingredient_names = {entry.product.strip().lower() for entry in recipe_ingredients}
        matched_ingredients = list(ingredient_names & user_ingredients_set)
        matched_ingredients_count = len(matched_ingredients)

        if matched_ingredients_count == 0:
            continue

        total_ingredients_count = len(ingredient_names)
        match_ratio = matched_ingredients_count / total_ingredients_count if total_ingredients_count > 0 else 0

        variation_paths = recipe.variation_paths.split(',') if recipe.variation_paths else []
        results.append({
            "id": recipe.id,
            "title": recipe.title,
            "instructions": recipe.instructions,
            "type": recipe.type,
            "user_id": recipe.user_id,
            "image_path": recipe.image_path,
            "match_score": matched_ingredients_count,
            "match_ratio": round(match_ratio, 2),
            "all_image_paths": [recipe.image_path] + variation_paths,
            "matched_ingredients": matched_ingredients
        })

    return sorted(results, key=lambda r: (r['match_ratio'], r['match_score']), reverse=True)
