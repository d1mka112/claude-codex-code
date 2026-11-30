from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP

def points_web(value):
    return int(Decimal(value).quantize(Decimal("1"), rounding=ROUND_FLOOR))

def points_till(value):
    return int(Decimal(value).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
