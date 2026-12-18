from pathlib import Path
from playwright.sync_api import Page, expect


def test_frontend_index_loads(page: Page):
    html_path = Path(__file__).parent / "frontend" / "index.html"
    page.goto(html_path.as_uri())
    expect(page.locator("body")).to_be_visible()
def test_api_docs_page_loads(page: Page):
    page.goto("http://127.0.0.1:8000/docs")
    expect(page.get_by_text("ItemCreate").first).to_be_visible()

