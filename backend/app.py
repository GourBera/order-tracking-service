from flask import Flask, request, jsonify, send_from_directory
from backend.order_tracker import OrderTracker
from backend.in_memory_storage import InMemoryStorage

app = Flask(__name__, static_folder='../frontend')
in_memory_storage = InMemoryStorage()
order_tracker = OrderTracker(in_memory_storage)


# Centralized JSON error handlers

@app.errorhandler(400)
def bad_request(e):
    return jsonify({"error": str(e.description)}), 400

@app.errorhandler(404)
def not_found(e):
    return jsonify({"error": "Resource not found"}), 404

@app.errorhandler(409)
def conflict(e):
    return jsonify({"error": str(e.description)}), 409

@app.errorhandler(500)
def internal_error(e):
    return jsonify({"error": "Internal server error"}), 500


# Frontend routes

@app.route('/')
def serve_index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(app.static_folder, filename)


# API routes

@app.route('/api/orders', methods=['POST'])
def add_order_api():
    data = request.get_json()
    try:
        order = order_tracker.add_order(
            order_id=data.get("order_id", ""),
            item_name=data.get("item_name", ""),
            quantity=data.get("quantity", 0),
            customer_id=data.get("customer_id", ""),
            status=data.get("status", "pending"),
        )
        return jsonify(order), 201
    except ValueError as e:
        if "already exists" in str(e):
            return jsonify({"error": str(e)}), 409
        return jsonify({"error": str(e)}), 400


@app.route('/api/orders/<string:order_id>', methods=['GET'])
def get_order_api(order_id):
    try:
        order = order_tracker.get_order_by_id(order_id)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    if order is None:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order), 200


@app.route('/api/orders/<string:order_id>/status', methods=['PUT'])
def update_order_status_api(order_id):
    data = request.get_json()
    new_status = data.get("new_status", "")
    try:
        updated_order = order_tracker.update_order_status(order_id, new_status)
        return jsonify(updated_order), 200
    except ValueError as e:
        if "not found" in str(e):
            return jsonify({"error": str(e)}), 404
        return jsonify({"error": str(e)}), 400


@app.route('/api/orders', methods=['GET'])
def list_orders_api():
    status = request.args.get("status")
    customer_id = request.args.get("customer_id")
    try:
        if customer_id and status:
            orders = order_tracker.list_orders_by_customer(customer_id, status=status)
        elif customer_id:
            orders = order_tracker.list_orders_by_customer(customer_id)
        elif status:
            orders = order_tracker.list_orders_by_status(status)
        else:
            orders = order_tracker.list_all_orders()
        return jsonify(orders), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/orders/<string:order_id>', methods=['DELETE'])
def delete_order_api(order_id):
    """Delete an order by ID. Returns 204 on success. (Standout Feature)"""
    try:
        order_tracker.delete_order(order_id)
        return '', 204
    except ValueError as e:
        if "not found" in str(e):
            return jsonify({"error": str(e)}), 404
        return jsonify({"error": str(e)}), 400


if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True)
