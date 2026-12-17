import pytest
class LostAndFoundService:
    def __init__(self):
        self.items = []
    def add_item(self, title, status):
            if not title or not title.strip():
             raise ValueError("Title required")
            item = {"title": title.strip(), "status": status}
            self.items.append(item)
            return item
def test_add_item_success():
    s = LostAndFoundService()
    res = s.add_item("Black Wallet", "Lost")
    assert res == {"title": "Black Wallet", "status": "Lost"}

def test_add_item_empty_raises():
    s = LostAndFoundService()
    with pytest.raises(ValueError):
        s.add_item("", "Lost")
