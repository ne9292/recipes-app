import json
from flask import Blueprint, request, jsonify

from src.BLL import recipe_service
from src.BLL.errors import ValidationError
from src.BLL.auth_decorators import login_required, get_current_user, get_current_user_optional

main_bp = Blueprint('main', __name__)


def _current_user_id():
    user = get_current_user_optional()
    return user.id if user else None


def _read_recipe_payload() -> dict:
    """ נתוני המתכון מגיעים כ-JSON בשדה recipe_data (כשיש תמונה) או כגוף JSON רגיל """
    raw = request.form.get('recipe_data')
    if raw is not None:
        try:
            return json.loads(raw)
        except (TypeError, ValueError):
            raise ValidationError("פורמט לא תקין לשדה recipe_data")
    return request.get_json(silent=True) or {}


@main_bp.route('/recipes', methods=['GET'])
def list_recipes():
    ingredients = [i.strip() for i in (request.args.get('ingredients') or '').split(',') if i.strip()]
    recipes = recipe_service.list_recipes(
        category_id=request.args.get('category_id', type=int),
        kosher_type=request.args.get('type'),
        ingredients=ingredients,
        sort=request.args.get('sort', ''),
        current_user_id=_current_user_id(),
    )
    return jsonify(recipes), 200


@main_bp.route('/recipes/favorites', methods=['GET'])
@login_required
def list_my_favorites():
    return jsonify(recipe_service.list_favorites(get_current_user())), 200


@main_bp.route('/recipes/<int:recipe_id>', methods=['GET'])
def get_single_recipe(recipe_id):
    # ?view=0 - טעינה בלי לספור צפייה (למשל במסך העריכה)
    count_view = request.args.get('view') != '0'
    return jsonify(recipe_service.get_recipe(recipe_id, _current_user_id(), count_view)), 200


@main_bp.route('/recipes/add', methods=['POST'])
@login_required
def add_recipe():
    recipe = recipe_service.create_recipe(
        get_current_user(), _read_recipe_payload(), request.files.get('image_file')
    )
    return jsonify({"message": "המתכון נוסף בהצלחה.", "recipe": recipe}), 201


@main_bp.route('/recipes/edit/<int:recipe_id>', methods=['PUT'])
@login_required
def edit_recipe(recipe_id):
    recipe = recipe_service.update_recipe(
        get_current_user(), recipe_id, _read_recipe_payload(), request.files.get('image_file')
    )
    return jsonify({"message": "המתכון עודכן בהצלחה", "recipe": recipe}), 200


@main_bp.route('/recipes/delete/<int:recipe_id>', methods=['DELETE'])
@login_required
def delete_recipe(recipe_id):
    recipe_service.delete_recipe(get_current_user(), recipe_id)
    return jsonify({"message": "המתכון והתמונות נמחקו בהצלחה."}), 200
