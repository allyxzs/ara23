import httpx
from .config import settings

async def search_web(query: str, limit: int = 6) -> list[dict]:
    provider = settings.search_provider.lower()
    async with httpx.AsyncClient(timeout=25, follow_redirects=True) as client:
        if provider == "serper" and settings.serper_api_key:
            response = await client.post("https://google.serper.dev/search", headers={"X-API-KEY": settings.serper_api_key, "Content-Type": "application/json"}, json={"q": query, "num": limit})
            response.raise_for_status()
            data = response.json()
            return [{"title": x.get("title", "Untitled"), "url": x.get("link", ""), "snippet": x.get("snippet", ""), "score": 0.65} for x in data.get("organic", []) if x.get("link")]
        if settings.tavily_api_key:
            response = await client.post("https://api.tavily.com/search", json={"api_key": settings.tavily_api_key, "query": query, "max_results": limit, "search_depth": "advanced", "include_answer": False})
            response.raise_for_status()
            data = response.json()
            return [{"title": x.get("title", "Untitled"), "url": x.get("url", ""), "snippet": x.get("content", ""), "score": float(x.get("score", 0.5))} for x in data.get("results", []) if x.get("url")]
    raise RuntimeError("Configure TAVILY_API_KEY or SERPER_API_KEY to run live research.")
