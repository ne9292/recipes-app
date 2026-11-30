from flask import Blueprint, request, jsonify
from src.BLL import interaction_service
from src.BLL.auth_decorators import login_required, get_current_user

interaction_bp = Blueprint('interaction', __name__, url_prefix='/interactions')


@interaction_bp.route('/like/<int:recipe_id>', methods=['POST'])
@login_required
def handle_like(recipe_id):
    return jsonify(interaction_service.toggle_like(get_current_user(), recipe_id)), 200


@interaction_bp.route('/favorite/<int:recipe_id>', methods=['POST'])
@login_required
def handle_favorite(recipe_id):
    return jsonify(interaction_service.toggle_favorite(get_current_user(), recipe_id)), 200


@interaction_bp.route('/comment/<int:recipe_id>', methods=['POST'])
@login_required
def post_comment(recipe_id):
    data = request.get_json(silent=True) or {}
    comment = interaction_service.add_comment(
        get_current_user(), recipe_id, data.get('text'), data.get('parent_id')
    )
    return jsonify({"message": "התגובה נוספה בהצלחה", "comment_id": comment.id}), 201


@interaction_bp.route('/comments/<int:recipe_id>', methods=['GET'])
def fetch_comments(recipe_id):
    return jsonify(interaction_service.list_comments(recipe_id)), 200


@interaction_bp.route('/comment/<int:comment_id>', methods=['DELETE'])
@login_required
def remove_comment(comment_id):
    interaction_service.delete_comment(get_current_user(), comment_id)
    return jsonify({"message": "התגובה נמחקה בהצלחה"}), 200
