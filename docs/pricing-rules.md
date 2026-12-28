# Pricing rules

- Money is whole cents (integers). Never floats.
- `calculate_total(items, discount_percent)` returns an int number of cents.
- Each item is `{"price_cents": int, "quantity": int}`.
- price_cents >= 0, quantity >= 1, discount_percent is an int from 0 to 100.
- Anything else (bools, floats, strings, missing keys) raises ValueError.
- Apply the discount to the order subtotal once, then round half UP (52.5 -> 53).
- An empty order costs 0.

# Shipping rules

- `shipping_fee(total_cents)`: total_cents is an int >= 0, else ValueError.
- Orders of 5000 cents or more ship free. Otherwise the fee is 499.
- An empty order (0) has no fee.
