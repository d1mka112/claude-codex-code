SHIPPING_LINE_LABEL = "Доставка"


def shipping_line(amount_cents: int) -> dict[str, object]:
    return {"id": "shipping", "label": SHIPPING_LINE_LABEL, "amount_cents": amount_cents}
