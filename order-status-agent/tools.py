"""Order lookup tools and schemas."""

ORDERS = {
    "A123": {"status": "shipped", "item": "Wireless mouse", "eta": "2027-01-04"},
    "A124": {"status": "processing", "item": "Mechanical keyboard", "eta": "2027-01-09"},
    "A125": {"status": "delivered", "item": "USB-C hub", "eta": None},
    "B200": {"status": "cancelled", "item": "Laptop stand", "eta": None},
    "B201": {"status": "out for delivery", "item": "Webcam", "eta": "2026-12-28"},
    "C300": {"status": "delayed", "item": "27-inch monitor", "eta": "2027-01-15"},
}

CUSTOMERS = {
    "maya@example.com": {"name": "Maya", "order_ids": ["A123", "B200"]},
    "sam@example.com": {"name": "Sam", "order_ids": ["C300"]},
}


def lookup_order_status(order_id: str) -> dict:
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if order is None:
        return {"found": False, "order_id": order_id, "message": "Order not found"}
    return {"found": True, "order_id": order_id, **order}


def lookup_customer(email: str) -> dict:
    email = email.strip().lower()
    customer = CUSTOMERS.get(email)
    if customer is None:
        return {"found": False, "email": email, "message": "Customer not found"}
    return {"found": True, "email": email, **customer}


TOOL_SCHEMAS = [
    {
        "type": "function",
        "name": "lookup_order_status",
        "description": "Look up the current shipping status of an order by its ID.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID, e.g. 'A123'."}
            },
            "required": ["order_id"],
        },
    },
    {
        "type": "function",
        "name": "lookup_customer",
        "description": "Look up a customer by email address to get their name and order IDs.",
        "parameters": {
            "type": "object",
            "properties": {
                "email": {"type": "string", "description": "The customer's email address."}
            },
            "required": ["email"],
        },
    },
]

TOOL_FUNCTIONS = {
    "lookup_order_status": lookup_order_status,
    "lookup_customer": lookup_customer,
}
