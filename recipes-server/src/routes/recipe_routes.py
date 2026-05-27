from flask import Blueprint, request, jsonify, current_app
import os
import json
import logging

from src.DAL.db_instance import db
from src.DAL.recipe import Recipe, IngredientEntry
from src.DAL.user import User

from src.BLL.image_instance import save_and_process_image
from src.BLL.recipe_service import search_recipes_by_ingredients
from src.BLL.auth_decorators import AuthorizationService
from src.BLL.token_service import get_user_id_from_request

logger = logging.getLogger(__name__)

main_bp = Blueprint('main', __name__)


@main_bp.route('/recipes', methods=['GET'])
def list_recipes():
    ingredients_query = request.args.get('ingredients')
    sort_by = request.args.get('sort')
    if ingredients_query:
        user_ingredients = [item.strip() for item in ingredients_query.split(',') if item.strip()]
        return jsonify(search_recipes_by_ingredients(user_ingredients))

    query = Recipe.query
    if sort_by == 'time':
        query = query.order_by(Recipe.prep_time.asc())
    all_recipes = query.all()
    recipes_list = []
    for recipe in all_recipes:
        variation_paths = recipe.variation_paths.split(',') if recipe.variation_paths else []
        recipes_list.append({
            "id": recipe.id,
            "title": recipe.title,
            "image_path": recipe.image_path,
            "instructions": recipe.instructions,
            "type": recipe.type,
            "user_id": recipe.user_id,
            "prep_time": recipe.prep_time,
            "all_image_paths": [recipe.image_path] + variation_paths,
            "ingredients": [
                {"product": ing.product, "amount": ing.amount, "unit": ing.unit}
                for ing in recipe.ingredients
            ]
        })
    return jsonify(recipes_list)


@main_bp.route('/recipes/delete', methods=['DELETE'])
def delete_recipe():
    user_id = get_user_id_from_request()
    if not user_id:
        return jsonify({"error": "נדרש אימות"}), 401
    admin = User.query.get(user_id)
    if not admin:
        return jsonify({"error": "משתמש לא נמצא במסד נתונים"}), 404
    try:
        AuthorizationService.require_admin(admin)
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403

    recipe_id = request.args.get('id', type=int)
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"error": "מתכון לא נמצא"}), 404

    image_paths = [recipe.image_path]
    if recipe.variation_paths:
        image_paths += recipe.variation_paths.split(',')

    for path in image_paths:
        if not path:
            continue
        clean_path = path.lstrip('/')
        if clean_path.startswith('static/'):
            clean_path = clean_path.replace('static/', '', 1)
        full_path = os.path.normpath(os.path.join(current_app.static_folder, clean_path))
        logger.debug("Trying to delete: %s", full_path)
        if os.path.exists(full_path):
            try:
                os.remove(full_path)
                logger.info("Deleted image: %s", full_path)
            except Exception as e:
                logger.error("Error deleting file %s: %s", full_path, e)
        else:
            logger.warning("File not found on disk: %s", full_path)

    db.session.delete(recipe)
    db.session.commit()
    return jsonify({"message": "המתכון והתמונות נמחקו בהצלחה."}), 200


@main_bp.route('/recipes/add', methods=['POST'])
def add_recipe():
    user_id = get_user_id_from_request()
    if not user_id:
        return jsonify({"error": "נדרש אימות"}), 401
    id_user = User.query.get(user_id)
    if not id_user:
        return jsonify({"error": "משתמש לא נמצא במסד נתונים"}), 404

    try:
        AuthorizationService.require_uploader(id_user)
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403

    if 'image_file' not in request.files:
        return jsonify({"error": "לא נמצא קובץ תמונה (image_file) בבקשה."}), 400
    image_file = request.files['image_file']
    if image_file.filename == '':
        return jsonify({"error": "לא נבחר קובץ."}), 400

    try:
        recipe_data_json = request.form.get('recipe_data')
        if not recipe_data_json:
            return jsonify({"error": "לא נמצא שדה 'recipe_data' בבקשה."}), 400
        data = json.loads(recipe_data_json)
        title = data.get('title')
        instructions = data.get('instructions')
        recipe_type = data.get('type')
        ingredients_list = data.get('ingredients', [])
        if not title or not instructions or not recipe_type:
            return jsonify({"error": "חסרים שדות חובה במתכון."}), 400
    except Exception:
        return jsonify({"error": "פורמט JSON לא תקין לשדה 'recipe_data'."}), 400

    try:
        image_paths = save_and_process_image(image_file)
        original_path_web = image_paths["original_path_web"]
        processed_paths_web = image_paths["processed_paths_web"]
    except Exception as e:
        logger.error("שגיאה קריטית בעיבוד תמונה: %s", e)
        return jsonify({"error": "שגיאה פנימית בשמירה או עיבוד התמונה."}), 500

    variation_paths_string = ','.join(processed_paths_web)
    new_recipe = Recipe(
        title=title,
        image_path=original_path_web,
        variation_paths=variation_paths_string,
        instructions=instructions,
        type=recipe_type,
        user_id=id_user.id
    )
    db.session.add(new_recipe)
    db.session.flush()

    new_ingredients = [
        IngredientEntry(
            product=ing.get('product'),
            amount=ing.get('amount'),
            unit=ing.get('unit'),
            recipe_id=new_recipe.id
        )
        for ing in ingredients_list
    ]
    db.session.add_all(new_ingredients)
    db.session.commit()

    all_image_paths = [original_path_web] + processed_paths_web
    return jsonify({
        "message": "המתכון נוסף בהצלחה.",
        "recipe_id": new_recipe.id,
        "original_path": original_path_web,
        "processed_paths": processed_paths_web,
        "all_image_paths": all_image_paths
    }), 201
