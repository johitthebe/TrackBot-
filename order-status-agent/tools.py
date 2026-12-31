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


def classify_ticket_category(text: str) -> dict:
    """Classify support ticket into a category based on keywords."""
    text_lower = text.lower()
    
    # Billing keywords
    if any(word in text_lower for word in ['refund', 'return', 'money', 'charge', 'charged', 'billing', 'payment', 'credit']):
        return {"category": "billing", "confidence": "high"}
    
    # Shipping keywords
    elif any(word in text_lower for word in ['shipping', 'delivery', 'track', 'arrived', 'package', 'shipment', 'delayed', 'where is']):
        return {"category": "shipping", "confidence": "high"}
    
    # Bug/technical issue keywords
    elif any(word in text_lower for word in ['bug', 'error', 'crash', 'not working', 'broken', 'defect', 'issue', 'problem', 'can\'t', 'cannot']):
        return {"category": "bug", "confidence": "high"}
    
    # Other
    else:
        return {"category": "other", "confidence": "low"}


def check_refund_eligibility(order_id: str) -> dict:
    """Check if an order is eligible for refund."""
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    
    if order is None:
        return {
            "eligible": False,
            "reason": "Order not found",
            "order_id": order_id
        }
    
    status = order["status"]
    
    # Refund eligibility rules
    if status == "delivered":
        return {
            "eligible": True,
            "reason": "Order delivered, within 30-day return window",
            "order_id": order_id,
            "status": status
        }
    elif status == "shipped" or status == "out for delivery":
        return {
            "eligible": True,
            "reason": "Order can be returned once delivered",
            "order_id": order_id,
            "status": status
        }
    elif status == "cancelled":
        return {
            "eligible": False,
            "reason": "Order already cancelled, refund will be processed automatically",
            "order_id": order_id,
            "status": status
        }
    elif status == "processing":
        return {
            "eligible": True,
            "reason": "Order can be cancelled before shipping",
            "order_id": order_id,
            "status": status
        }
    elif status == "delayed":
        return {
            "eligible": True,
            "reason": "Delayed order can be cancelled",
            "order_id": order_id,
            "status": status
        }
    else:
        return {
            "eligible": False,
            "reason": f"Unknown status: {status}",
            "order_id": order_id,
            "status": status
        }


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
    {
        "type": "function",
        "name": "classify_ticket_category",
        "description": "Classify a support ticket into a category (billing, shipping, bug, or other) based on the ticket text.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "The ticket subject and body text to classify."}
            },
            "required": ["text"],
        },
    },
    {
        "type": "function",
        "name": "check_refund_eligibility",
        "description": "Check if a specific order is eligible for a refund or return based on its current status.",
        "parameters": {
            "type": "object",
            "properties": {
                "order_id": {"type": "string", "description": "The order ID to check refund eligibility for."}
            },
            "required": ["order_id"],
        },
    },
]

TOOL_FUNCTIONS = {
    "lookup_order_status": lookup_order_status,
    "lookup_customer": lookup_customer,
    "classify_ticket_category": classify_ticket_category,
    "check_refund_eligibility": check_refund_eligibility,
}
