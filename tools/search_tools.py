import json
import os
import requests
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field


class SearchInput(BaseModel):
    """Input schema for search."""
    query: str = Field(..., description="The search query")


class SearchInternetTool(BaseTool):
    name: str = "Search internet"
    description: str = "Useful to search the internet about a given topic and return relevant results."
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str) -> str:
        """Search the internet for a given query."""
        return SearchTools._search(query)


class SearchInstagramTool(BaseTool):
    name: str = "Search instagram"
    description: str = "Useful to search for instagram posts about a given topic and return relevant results."
    args_schema: Type[BaseModel] = SearchInput

    def _run(self, query: str) -> str:
        """Search Instagram for a given query."""
        query = f"site:instagram.com {query}"
        return SearchTools._search(query)


class SearchTools:
    # Instantiate tools as class attributes
    search_internet = SearchInternetTool()
    search_instagram = SearchInstagramTool()

    @staticmethod
    def _search(query: str, n_results: int = 5) -> str:
        """Perform the actual search using Serper API."""
        try:
            url = "https://google.serper.dev/search"
            payload = json.dumps({"q": query})
            headers = {
                'X-API-KEY': os.environ['SERPER_API_KEY'],
                'content-type': 'application/json'
            }
            response = requests.request("POST", url, headers=headers, data=payload)
            
            if response.status_code != 200:
                return f"Error searching: HTTP {response.status_code}"
            
            results = response.json().get('organic', [])
            result_strings = []
            
            for result in results[:n_results]:
                try:
                    result_strings.append('\n'.join([
                        f"Title: {result['title']}",
                        f"Link: {result['link']}",
                        f"Snippet: {result['snippet']}",
                        "\n-----------------"
                    ]))
                except KeyError:
                    continue

            content = '\n'.join(result_strings)
            return f"\nSearch result: {content}\n"
        
        except Exception as e:
            return f"Error searching: {str(e)}"