"""Task definitions. Expected answers stay on the host and never enter the sandbox."""
def order(*pairs):
    return [{"price_cents": p, "quantity": q} for p, q in pairs]

ERR = "ValueError"

TASKS = {
    "checkout": {
        "file": "shop/checkout.py",
        "function": "calculate_total",
        "goal": "Fix calculate_total so it follows docs/pricing-rules.md.",
        "cases": [  # (args, expected)
            ([order((1000, 2)), 0], 2000),
            ([order((1000, 2)), 10], 1800),
            ([order((105, 1)), 50], 53),
            ([order((125, 1)), 50], 63),
            ([order(), 0], 0),
            ([order((999, 3)), 100], 0),
            ([order((100, -1)), 0], ERR),
            ([order((100, 0)), 0], ERR),
            ([order((-5, 1)), 0], ERR),
            ([order((100, 1)), 101], ERR),
            ([order((100, 1)), -1], ERR),
            ([order((100, True)), 0], ERR),
            ([order((10.5, 1)), 0], ERR),
            ([order((100, 1)), 12.5], ERR),
            ([[{"price_cents": 100}], 0], ERR),
        ],
    },
    "shipping": {
        "file": "shop/shipping.py",
        "function": "shipping_fee",
        "goal": "Fix shipping_fee so it follows the shipping rules in docs/pricing-rules.md.",
        "cases": [
            ([0], 0), ([1], 499), ([4999], 499), ([5000], 0), ([9000], 0),
            ([-1], ERR), ([10.0], ERR), ([True], ERR),
        ],
    },
}

# Never shown to the model. Used only to accept or reject the finished work.
TASKS["checkout"]["holdout"] = [
    ([order((333, 3)), 15], 849), ([order((1, 1)), 50], 1), ([order((250, 1), (105, 3)), 50], 283),
    ([order((100, 1)), True], ERR), ([order((100, 2.0)), 0], ERR),
]
TASKS["shipping"]["holdout"] = [([2500], 499), ([5001], 0), (["5000"], ERR)]
