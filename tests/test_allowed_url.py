"""The browser must never leave kleinanzeigen.de, whatever URL a caller sends."""

import pytest
from fastapi.testclient import TestClient

import scrapers.inserate_by_url as by_url_scraper
from main import app
from utils.allowed_url import is_allowed_url

client = TestClient(app)

ALLOWED = [
    "https://www.kleinanzeigen.de/s-autos/golf/k0c216?sortingField=SORTING_DATE",
    "https://kleinanzeigen.de/",
    "https://static.kleinanzeigen.de/static/css/vip.css",
    "https://WWW.KLEINANZEIGEN.DE:443/s-autos/c216",
]

FOREIGN = [
    "",
    "www.kleinanzeigen.de/s-autos/c216",
    "http://www.kleinanzeigen.de/s-autos/c216",
    "http://signal-api:8080/v1/accounts",
    "http://127.0.0.1:8080/",
    "https://169.254.169.254/latest/meta-data/",
    "file:///etc/passwd",
    "javascript:alert(1)",
    "https://evil.example/www.kleinanzeigen.de",
    "https://notkleinanzeigen.de/",
    "https://www.ebay-kleinanzeigen.de/",
    "https://www.kleinanzeigen.de.evil.example/",
    "https://www.kleinanzeigen.de:8443/",
    # Python reads the host as kleinanzeigen.de here, Chromium as evil.example
    "https://evil.example\\@www.kleinanzeigen.de/",
    "https://user:pw@www.kleinanzeigen.de/",
    "https://[::1/",
]


@pytest.mark.parametrize("url", ALLOWED)
def test_kleinanzeigen_urls_are_allowed(url):
    assert is_allowed_url(url)


@pytest.mark.parametrize("url", FOREIGN)
def test_other_urls_are_refused(url):
    assert not is_allowed_url(url)


@pytest.mark.parametrize("url", FOREIGN)
def test_inserate_by_url_never_scrapes_other_urls(url, monkeypatch):
    async def must_not_run(**kwargs):
        raise AssertionError(f"scraper called with {kwargs['base_url']}")

    monkeypatch.setattr(by_url_scraper, "scrape_by_url", must_not_run)
    monkeypatch.setattr(app.state, "browser_manager", object(), raising=False)

    assert client.post("/inserate-by-url", json={"url": url}).status_code == 422
