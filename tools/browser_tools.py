import json
import os
import requests
from crewai import Agent, Task, LLM
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field
from unstructured.partition.html import partition_html


class WebsiteInput(BaseModel):
    """Input schema for scraping website."""
    website: str = Field(..., description="The full URL of the website to scrape, e.g., https://google.com")


class ScrapeAndSummarizeWebsiteTool(BaseTool):
    name: str = "Scrape website content"
    description: str = "Useful to scrape and summarize a website content. Pass the full URL, e.g., https://google.com"
    args_schema: Type[BaseModel] = WebsiteInput

    def _run(self, website: str) -> str:
        """Scrape and summarize website content."""
        try:
            url = f"https://chrome.browserless.io/content?token={os.environ['BROWSERLESS_API_KEY']}"
            payload = json.dumps({"url": website})
            headers = {'cache-control': 'no-cache', 'content-type': 'application/json'}
            response = requests.request("POST", url, headers=headers, data=payload)
            
            if response.status_code != 200:
                return f"Error scraping website: HTTP {response.status_code}"
            
            elements = partition_html(text=response.text)
            content = "\n\n".join([str(el) for el in elements])
            content_chunks = [content[i:i + 8000] for i in range(0, len(content), 8000)]
            
            # Use CrewAI's native LLM with provider prefix
            model_name = os.environ.get('MODEL', 'openhermes')
            llm = LLM(
                model=f"ollama/{model_name}",
                base_url="http://localhost:11434"
            )
            
            summaries = []
            for chunk in content_chunks:
                agent = Agent(
                    role='Principal Researcher',
                    goal='Do amazing research and summaries based on the content you are working with',
                    backstory="You're a Principal Researcher at a big company and you need to do research about a given topic.",
                    llm=llm,
                    allow_delegation=False
                )
                task = Task(
                    description=f'Analyze and make a LONG summary of the content below, make sure to include ALL relevant information in the summary, return only the summary nothing else.\n\nCONTENT\n----------\n{chunk}',
                    agent=agent,
                    expected_output="A comprehensive summary of the content"
                )
                summary = task.execute_sync()
                summaries.append(str(summary))
            
            final_content = "\n\n".join(summaries)
            return f'\nScraped Content: {final_content}\n'
        
        except Exception as e:
            return f"Error scraping website: {str(e)}"


class BrowserTools:
    scrape_and_summarize_website = ScrapeAndSummarizeWebsiteTool()