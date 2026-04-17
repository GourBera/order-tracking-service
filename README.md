# Udatracker — Order Tracking Service

## Reflection

- **Design decision — fail-fast validation:** In `update_order_status`, I validate the new status *before* querying storage. This avoids an unnecessary read when the input is clearly invalid, keeping error handling predictable and efficient. The same principle applies across all methods — field validation always runs first.
- **Testing insight — mock isolation caught real bugs:** Using mock storage in unit tests let me verify that `update_order_status` truly fails fast without touching storage. When I initially forgot to validate status before the `get_order` call, the `mock_storage.get_order.assert_not_called()` assertion caught it immediately, driving the correct implementation.
- **Next step — persistent storage and authentication:** The in-memory store resets on restart. A natural next step would be integrating SQLite or PostgreSQL for persistence, along with token-based authentication to secure the API endpoints.

## API Reference

### Create Order
```
POST /api/orders
Content-Type: application/json

{
  "order_id": "ORD001",
  "item_name": "Laptop",
  "quantity": 1,
  "customer_id": "CUST001",
  "status": "pending"        // optional, defaults to "pending"
}

Response: 201 Created
{
  "order_id": "ORD001",
  "item_name": "Laptop",
  "quantity": 1,
  "customer_id": "CUST001",
  "status": "pending"
}
```

```bash
curl -X POST http://127.0.0.1:5000/api/orders \
     -H "Content-Type: application/json" \
     -d '{"order_id":"ORD001","item_name":"Laptop","quantity":1,"customer_id":"CUST001"}'
```

### Get Order by ID
```
GET /api/orders/<order_id>

Response: 200 OK
{ "order_id": "ORD001", "item_name": "Laptop", ... }

Error: 404 Not Found
{ "error": "Order not found" }
```

```bash
curl http://127.0.0.1:5000/api/orders/ORD001
```

### Update Order Status
```
PUT /api/orders/<order_id>/status
Content-Type: application/json

{ "new_status": "shipped" }

Response: 200 OK
{ "order_id": "ORD001", ..., "status": "shipped" }

Errors: 400 (invalid status), 404 (order not found)
```

```bash
curl -X PUT http://127.0.0.1:5000/api/orders/ORD001/status \
     -H "Content-Type: application/json" \
     -d '{"new_status":"shipped"}'
```

### List All Orders
```
GET /api/orders

Response: 200 OK
[ { "order_id": "ORD001", ... }, { "order_id": "ORD002", ... } ]
```

### Filter Orders by Status
```
GET /api/orders?status=pending

Response: 200 OK
[ { "order_id": "ORD001", ..., "status": "pending" } ]
```

### Filter Orders by Customer
```
GET /api/orders?customer_id=CUST001
GET /api/orders?customer_id=CUST001&status=pending

Response: 200 OK
[ { "order_id": "ORD001", ..., "customer_id": "CUST001" } ]
```

### Delete Order
```
DELETE /api/orders/<order_id>

Response: 204 No Content

Error: 404 Not Found
{ "error": "Order with ID 'ORD999' not found." }
```

```bash
curl -X DELETE http://127.0.0.1:5000/api/orders/ORD001
```

### Valid Statuses
`pending` | `processing` | `shipped` | `delivered` | `cancelled`

## Running with Docker

```bash
docker build -t udatracker .
docker run -p 5000:5000 udatracker
```

Then open http://127.0.0.1:5000 in your browser.

Or use Docker Compose:
```bash
docker-compose up --build
```

## Project Structure

```
.
├── backend
│   ├── __init__.py
│   ├── app.py
│   ├── in_memory_storage.py
│   ├── order_tracker.py
│   ├── requirements.txt
│   └── tests
│       ├── __init__.py
│       ├── test_api.py
│       └── test_order_tracker.py
├── frontend
│   ├── css
│   │   └── style.css
│   ├── index.html
│   └── js
│       └── script.js
├── pytest.ini
└── README.md
```

## Frontend Page Layout
![img.png](img.png)