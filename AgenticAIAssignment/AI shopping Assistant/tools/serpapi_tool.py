from serpapi import GoogleSearch

from config.settings import settings
from tools.base_search_provider import BaseSearchProvider


class SerpApiTool(BaseSearchProvider):

    def search(self, query: str) -> dict:

        try:

            params = {
                "engine": "google_shopping",
                "q": query,
                "api_key": settings.SERPAPI_API_KEY,
                "gl": "in",
                "hl": "en",
            }

            search = GoogleSearch(params)

            return search.get_dict()

        except Exception as e:
            raise RuntimeError(f"SERPAPI search failed: {e}")