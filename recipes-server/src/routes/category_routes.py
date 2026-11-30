from flask import Blueprint, jsonify, request
from src.BLL import category_service
from src.BLL.auth_decorators import admin_required

category_bp = Blueprint('category', __name__)


@category_bp.route('/categories', methods=['GET'])
def list_categories():
    return jsonify(category_service.list_categories()), 200


@category_bp.route('/categories/<int:category_id>', methods=['GET'])
def get_category(category_id):
    return jsonify(category_service.get_category(category_id)), 200


@category_bp.route('/categories', methods=['POST'])
@admin_required
def add_category():
    new_cat = category_service.create_category(
        name=request.form.get('name'),
        description=request.form.get('description'),
        photo=request.files.get('photo'),
    )
    return jsonify({"message": "הקטגוריה נוצרה בהצלחה!", "id": new_cat.id}), 201


@category_bp.route('/categories/<int:category_id>', methods=['PUT'])
@admin_required
def edit_category(category_id):
    updated = category_service.update_category(
        category_id,
        name=request.form.get('name'),
        description=request.form.get('description'),
        photo=request.files.get('photo'),
    )
    return jsonify({"message": "הקטגוריה עודכנה בהצלחה", "category": updated}), 200


@category_bp.route('/categories/<int:category_id>', methods=['DELETE'])
@admin_required
def remove_category(category_id):
    category_service.delete_category(category_id)
    return jsonify({"message": "הקטגוריה נמחקה בהצלחה"}), 200
