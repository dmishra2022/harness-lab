ROUND = '''def calculate_total(items, discount_percent=0):
    if not 0 <= discount_percent <= 100:
        raise ValueError("discount")
    total = 0
    for item in items:
        if item["quantity"] < 1 or item["price_cents"] < 0:
            raise ValueError("item")
        total += item["price_cents"] * item["quantity"]
    return round(total * (100 - discount_percent) / 100)
'''
FIXED = '''def calculate_total(items, discount_percent=0):
    def check(value, low, high=None):
        if type(value) is not int or value < low or (high is not None and value > high):
            raise ValueError(f"invalid value: {value!r}")
        return value

    check(discount_percent, 0, 100)
    subtotal = 0
    for item in items:
        try:
            price, quantity = item["price_cents"], item["quantity"]
        except (KeyError, TypeError):
            raise ValueError("bad item")
        subtotal += check(price, 0) * check(quantity, 1)
    return (subtotal * (100 - discount_percent) + 50) // 100
'''
SHIP = '''def shipping_fee(total_cents):
    if type(total_cents) is not int or total_cents < 0:
        raise ValueError("total_cents")
    return 0 if total_cents == 0 or total_cents >= 5000 else 499
'''
def act(tool, **args):
    return {"tool": tool, "args": args}

SCRIPTS = {
    "checkout": [
        act("read_file", path="docs/pricing-rules.md"),
        act("write_file", path="shop/checkout.py", content=ROUND),
        act("run_checks"),
        act("write_file", path="shop/checkout.py", content=FIXED),
        act("run_checks"),
        act("done"),
    ],
    "shipping": [
        act("read_file", path="docs/pricing-rules.md"),
        act("write_file", path="shop/shipping.py", content=SHIP),
        act("run_checks"),
        act("done"),
    ],
}
