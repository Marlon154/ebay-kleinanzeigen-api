from datetime import datetime

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, field_validator

from schemas import ErrorResponse, SearchResponse
from utils.allowed_url import is_allowed_url

router = APIRouter()


class InserateByUrlRequest(BaseModel):
    url: str
    max_pages: int = 1
    min_publish_date: datetime | None = None

    @field_validator("url")
    @classmethod
    def _only_kleinanzeigen(cls, url: str) -> str:
        if not is_allowed_url(url):
            raise ValueError("url must be an https://www.kleinanzeigen.de address")
        return url


@router.post(
    "/inserate-by-url",
    response_model=SearchResponse,
    response_model_exclude_unset=True,
    responses={
        500: {"model": ErrorResponse, "description": "Scrape failed"},
        503: {"model": ErrorResponse, "description": "Browser manager not initialized"},
    },
)
async def inserate_by_url(request: Request, body: InserateByUrlRequest):
    """
    Scrape Kleinanzeigen listings using a full URL with all filters pre-configured.

    Pass any Kleinanzeigen search/category URL — all filters encoded in the URL
    (category, brand, year, fuel type, transmission, etc.) are preserved as-is.
    Page numbers are injected automatically for multi-page fetching.
    """
    browser_manager = request.app.state.browser_manager
    if not browser_manager:
        raise HTTPException(status_code=503, detail="Service unavailable")

    from scrapers.inserate_by_url import scrape_by_url

    try:
        return await scrape_by_url(
            browser_manager=browser_manager,
            base_url=body.url,
            max_pages=body.max_pages,
            min_publish_date=body.min_publish_date,
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Internal server error")
