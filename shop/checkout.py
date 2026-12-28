def calculate_total(items, discount_percent=0):
    total = 0.0
    for item in items:
        total += item["price_cents"] * item["quantity"]
    return int(total - total * discount_percent / 100)
