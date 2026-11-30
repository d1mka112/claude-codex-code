from storage import get, save

def create_order(db, payload):
    order_id = save(db, gift_note=payload.get("note"))
    return get(db, order_id)

def import_order(db, payload):
    order_id = save(db, gift_note=payload.get("gift_note"))
    return get(db, order_id)
