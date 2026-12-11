import asyncio
from tavily import AsyncTavilyClient

class SearchEngine:
    def __init__(self):
        self._tavily_client = AsyncTavilyClient()
        self.tavily_provider_str = "Tavily"
        
    async def get_information(self, search_query, **params: str | int | bool):
        tavily_result = await self._tavily_client.search(search_query, max_results=params.get("max_results", None))
        
        return {
            "tavily_data": {
                "result": tavily_result,
                "provider": self.tavily_provider_str
            }
        }
    
    async def discover_sources(self, *queries: str):
        results = await asyncio.gather(
            *(self.get_information(query, max_results=5) for query in queries),
            return_exceptions=True
        )
        
        return results