# This module contains the OrderTracker class, which encapsulates the core
# business logic for managing orders.

class OrderTracker:
    """
    Manages customer orders, providing functionalities to add, update,
    and retrieve order information.
    """

    VALID_STATUSES = {"pending", "processing", "shipped", "delivered", "cancelled"}

    def __init__(self, storage):
        required_methods = ['save_order', 'get_order', 'get_all_orders']
        for method in required_methods:
            if not hasattr(storage, method) or not callable(getattr(storage, method)):
                raise TypeError(f"Storage object must implement a callable '{method}' method.")
        self.storage = storage

    def add_order(self, order_id: str, item_name: str, quantity: int, customer_id: str, status: str = "pending"):
        # Validate required fields
        if not order_id or not order_id.strip():
            raise ValueError("Order ID is required.")
        if not item_name or not item_name.strip():
            raise ValueError("Item name is required.")
        if not customer_id or not customer_id.strip():
            raise ValueError("Customer ID is required.")
        if not isinstance(quantity, int) or quantity <= 0:
            raise ValueError("Quantity must be a positive integer.")
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'.")

        # Check for duplicate order ID
        if self.storage.get_order(order_id) is not None:
            raise ValueError(f"Order with ID '{order_id}' already exists.")

        order = {
            "order_id": order_id,
            "item_name": item_name,
            "quantity": quantity,
            "customer_id": customer_id,
            "status": status,
        }
        self.storage.save_order(order_id, order)
        return order

    def get_order_by_id(self, order_id: str):
        if not order_id or not order_id.strip():
            raise ValueError("Order ID is required.")
        return self.storage.get_order(order_id)

    def update_order_status(self, order_id: str, new_status: str):
        # Fail fast: validate status before touching storage
        if new_status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{new_status}'.")
        if not order_id or not order_id.strip():
            raise ValueError("Order ID is required.")

        order = self.storage.get_order(order_id)
        if order is None:
            raise ValueError(f"Order with ID '{order_id}' not found.")

        updated_order = order.copy()
        updated_order["status"] = new_status
        self.storage.save_order(order_id, updated_order)
        return updated_order

    def list_all_orders(self):
        return list(self.storage.get_all_orders().values())

    def list_orders_by_status(self, status: str):
        if not status or not status.strip():
            raise ValueError("Status filter is required.")
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'.")
        all_orders = self.storage.get_all_orders()
        return [order for order in all_orders.values() if order["status"] == status]

    def delete_order(self, order_id: str):
        """Delete an order by ID. Raises ValueError if not found."""
        if not order_id or not order_id.strip():
            raise ValueError("Order ID is required.")
        order = self.storage.get_order(order_id)
        if order is None:
            raise ValueError(f"Order with ID '{order_id}' not found.")
        self.storage.delete_order(order_id)

    def list_orders_by_customer(self, customer_id: str, status: str = None):
        """List orders filtered by customer_id, optionally also by status."""
        if not customer_id or not customer_id.strip():
            raise ValueError("Customer ID is required.")
        if status is not None and status not in self.VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'.")
        all_orders = self.storage.get_all_orders()
        results = [o for o in all_orders.values() if o["customer_id"] == customer_id]
        if status is not None:
            results = [o for o in results if o["status"] == status]
        return results
