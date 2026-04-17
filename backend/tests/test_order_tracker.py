import pytest
from unittest.mock import Mock
from ..order_tracker import OrderTracker

# --- Fixtures for Unit Tests ---

@pytest.fixture
def mock_storage():
    """
    Provides a mock storage object for tests.
    This mock will be configured to simulate various storage behaviors.
    """
    mock = Mock()
    # By default, mock get_order to return None (no order found)
    mock.get_order.return_value = None
    # By default, mock get_all_orders to return an empty dict
    mock.get_all_orders.return_value = {}
    return mock

@pytest.fixture
def order_tracker(mock_storage):
    """
    Provides an OrderTracker instance initialized with the mock_storage.
    """
    return OrderTracker(mock_storage)


# ============================================================
# add_order tests
# ============================================================

def test_add_order_successfully(order_tracker, mock_storage):
    """Tests adding a new order with default 'pending' status."""
    order_tracker.add_order("ORD001", "Laptop", 1, "CUST001")
    mock_storage.save_order.assert_called_once()


def test_add_order_raises_error_if_exists(order_tracker, mock_storage):
    """Tests that adding an order with a duplicate ID raises a ValueError."""
    mock_storage.get_order.return_value = {"order_id": "ORD_EXISTING"}
    with pytest.raises(ValueError, match="Order with ID 'ORD_EXISTING' already exists."):
        order_tracker.add_order("ORD_EXISTING", "New Item", 1, "CUST001")


def test_add_order_defaults_to_pending(order_tracker, mock_storage):
    """Tests that status defaults to 'pending' when not provided."""
    result = order_tracker.add_order("ORD002", "Tablet", 2, "CUST002")
    assert result["status"] == "pending"


def test_add_order_with_explicit_valid_status(order_tracker, mock_storage):
    """Tests adding an order with an explicit valid status."""
    result = order_tracker.add_order("ORD003", "Phone", 1, "CUST003", status="processing")
    assert result["status"] == "processing"


def test_add_order_invalid_quantity_zero(order_tracker):
    """Tests that quantity of 0 raises a ValueError."""
    with pytest.raises(ValueError, match="Quantity must be a positive integer."):
        order_tracker.add_order("ORD004", "Mouse", 0, "CUST004")


def test_add_order_invalid_quantity_negative(order_tracker):
    """Tests that a negative quantity raises a ValueError."""
    with pytest.raises(ValueError, match="Quantity must be a positive integer."):
        order_tracker.add_order("ORD005", "Keyboard", -1, "CUST005")


def test_add_order_missing_order_id(order_tracker):
    """Tests that an empty order_id raises a ValueError."""
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.add_order("", "Item", 1, "CUST006")


def test_add_order_missing_item_name(order_tracker):
    """Tests that an empty item_name raises a ValueError."""
    with pytest.raises(ValueError, match="Item name is required."):
        order_tracker.add_order("ORD006", "", 1, "CUST006")


def test_add_order_missing_customer_id(order_tracker):
    """Tests that an empty customer_id raises a ValueError."""
    with pytest.raises(ValueError, match="Customer ID is required."):
        order_tracker.add_order("ORD007", "Item", 1, "")


def test_add_order_invalid_status(order_tracker):
    """Tests that an invalid status raises a ValueError."""
    with pytest.raises(ValueError, match="Invalid status 'unknown'."):
        order_tracker.add_order("ORD008", "Item", 1, "CUST008", status="unknown")


# ============================================================
# get_order_by_id tests
# ============================================================

def test_get_order_existing(order_tracker, mock_storage):
    """Tests retrieving an existing order by ID."""
    expected_order = {
        "order_id": "ORD001", "item_name": "Laptop",
        "quantity": 1, "customer_id": "CUST001", "status": "pending"
    }
    mock_storage.get_order.return_value = expected_order
    result = order_tracker.get_order_by_id("ORD001")
    assert result == expected_order
    mock_storage.get_order.assert_called_with("ORD001")


def test_get_order_non_existent(order_tracker, mock_storage):
    """Tests that a non-existent order returns None."""
    mock_storage.get_order.return_value = None
    result = order_tracker.get_order_by_id("NONEXISTENT")
    assert result is None


def test_get_order_empty_id_raises(order_tracker):
    """Tests that an empty order ID raises a ValueError."""
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.get_order_by_id("")


# ============================================================
# update_order_status tests
# ============================================================

def test_update_order_status_success(order_tracker, mock_storage):
    """Tests successfully updating an order's status."""
    existing_order = {
        "order_id": "ORD001", "item_name": "Laptop",
        "quantity": 1, "customer_id": "CUST001", "status": "pending"
    }
    mock_storage.get_order.return_value = existing_order
    result = order_tracker.update_order_status("ORD001", "shipped")
    assert result["status"] == "shipped"
    mock_storage.save_order.assert_called_once()


def test_update_order_status_invalid_status(order_tracker, mock_storage):
    """Tests that an invalid status raises ValueError without hitting storage."""
    with pytest.raises(ValueError, match="Invalid status 'invalid'."):
        order_tracker.update_order_status("ORD001", "invalid")
    # Should fail fast — storage should NOT be queried
    mock_storage.get_order.assert_not_called()


def test_update_order_status_non_existent_order(order_tracker, mock_storage):
    """Tests that updating a non-existent order raises ValueError."""
    mock_storage.get_order.return_value = None
    with pytest.raises(ValueError, match="Order with ID 'ORD999' not found."):
        order_tracker.update_order_status("ORD999", "shipped")


def test_update_order_status_empty_id_raises(order_tracker):
    """Tests that an empty order ID raises ValueError."""
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.update_order_status("", "shipped")


# ============================================================
# list_all_orders tests
# ============================================================

def test_list_all_orders_empty(order_tracker, mock_storage):
    """Tests listing orders when storage is empty returns an empty list."""
    mock_storage.get_all_orders.return_value = {}
    result = order_tracker.list_all_orders()
    assert result == []


def test_list_all_orders_multiple(order_tracker, mock_storage):
    """Tests listing multiple orders from storage."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "quantity": 2, "customer_id": "C2", "status": "shipped"},
    }
    result = order_tracker.list_all_orders()
    assert len(result) == 2
    order_ids = {o["order_id"] for o in result}
    assert order_ids == {"ORD001", "ORD002"}


# ============================================================
# list_orders_by_status tests
# ============================================================

def test_list_orders_by_status_matching(order_tracker, mock_storage):
    """Tests filtering orders by status returns only matching orders."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "quantity": 2, "customer_id": "C2", "status": "shipped"},
        "ORD003": {"order_id": "ORD003", "item_name": "Tablet", "quantity": 1, "customer_id": "C3", "status": "pending"},
    }
    result = order_tracker.list_orders_by_status("pending")
    assert len(result) == 2
    for order in result:
        assert order["status"] == "pending"


def test_list_orders_by_status_none_matching(order_tracker, mock_storage):
    """Tests filtering orders when no orders match the given status."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
    }
    result = order_tracker.list_orders_by_status("shipped")
    assert result == []


def test_list_orders_by_status_empty_storage(order_tracker, mock_storage):
    """Tests filtering orders when storage is empty."""
    mock_storage.get_all_orders.return_value = {}
    result = order_tracker.list_orders_by_status("pending")
    assert result == []


def test_list_orders_by_status_empty_status_raises(order_tracker):
    """Tests that an empty status string raises ValueError."""
    with pytest.raises(ValueError, match="Status filter is required."):
        order_tracker.list_orders_by_status("")


def test_list_orders_by_status_invalid_status_raises(order_tracker):
    """Tests that an invalid status raises ValueError."""
    with pytest.raises(ValueError, match="Invalid status 'invalid'."):
        order_tracker.list_orders_by_status("invalid")


# ============================================================
# delete_order tests (Standout Feature)
# ============================================================

def test_delete_order_success(order_tracker, mock_storage):
    """Tests successfully deleting an existing order."""
    mock_storage.get_order.return_value = {
        "order_id": "ORD001", "item_name": "Laptop",
        "quantity": 1, "customer_id": "CUST001", "status": "pending"
    }
    order_tracker.delete_order("ORD001")
    mock_storage.delete_order.assert_called_once_with("ORD001")


def test_delete_order_non_existent(order_tracker, mock_storage):
    """Tests that deleting a non-existent order raises ValueError."""
    mock_storage.get_order.return_value = None
    with pytest.raises(ValueError, match="Order with ID 'ORD999' not found."):
        order_tracker.delete_order("ORD999")


def test_delete_order_empty_id_raises(order_tracker):
    """Tests that an empty order ID raises ValueError."""
    with pytest.raises(ValueError, match="Order ID is required."):
        order_tracker.delete_order("")


# ============================================================
# list_orders_by_customer tests (Standout Feature)
# ============================================================

def test_list_orders_by_customer_matching(order_tracker, mock_storage):
    """Tests filtering orders by customer_id returns only matching orders."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "quantity": 2, "customer_id": "C2", "status": "shipped"},
        "ORD003": {"order_id": "ORD003", "item_name": "Tablet", "quantity": 1, "customer_id": "C1", "status": "shipped"},
    }
    result = order_tracker.list_orders_by_customer("C1")
    assert len(result) == 2
    for order in result:
        assert order["customer_id"] == "C1"


def test_list_orders_by_customer_none_matching(order_tracker, mock_storage):
    """Tests filtering orders when no orders match the given customer."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
    }
    result = order_tracker.list_orders_by_customer("C999")
    assert result == []


def test_list_orders_by_customer_empty_id_raises(order_tracker):
    """Tests that an empty customer_id raises ValueError."""
    with pytest.raises(ValueError, match="Customer ID is required."):
        order_tracker.list_orders_by_customer("")


def test_list_orders_by_customer_and_status(order_tracker, mock_storage):
    """Tests filtering orders by both customer_id and status."""
    mock_storage.get_all_orders.return_value = {
        "ORD001": {"order_id": "ORD001", "item_name": "Laptop", "quantity": 1, "customer_id": "C1", "status": "pending"},
        "ORD002": {"order_id": "ORD002", "item_name": "Phone", "quantity": 2, "customer_id": "C1", "status": "shipped"},
        "ORD003": {"order_id": "ORD003", "item_name": "Tablet", "quantity": 1, "customer_id": "C2", "status": "pending"},
    }
    result = order_tracker.list_orders_by_customer("C1", status="pending")
    assert len(result) == 1
    assert result[0]["order_id"] == "ORD001"
