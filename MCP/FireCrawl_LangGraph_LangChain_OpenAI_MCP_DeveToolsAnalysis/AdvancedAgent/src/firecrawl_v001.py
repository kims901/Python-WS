import os
from firecrawl import V1FirecrawlApp, V1ScrapeOptions
from dotenv import load_dotenv

load_dotenv()


class FireCrawlService:
    def __init__(self):
        api_key = os.getenv("FIRECRAWL_API_KEY")
        if not api_key:
            raise ValueError("FIRECRAWL_API_KEY not found in environment variables.")
        self.app = V1FirecrawlApp(api_key=api_key)

    def search_companies(self, query: str, limit: int = 5):
        try:
            result = self.app.search(
                query=f"{query} company pricing",
                limit=limit,
                scrape_options=V1ScrapeOptions(formats=["markdown"]),
            )
            return result
        except Exception as e:
            print(f"An error occurred during the search: {e}")
            return []

    def scrape_company_page(self, url: str):
        try:
            result = self.app.scrape_url(
                url=url,
                formats=["markdown"],
            )
            return result
        except Exception as e:
            print(f"An error occurred during scraping: {e}")
            return None


# if __name__ == "__main__":
#     service = FireCrawlService()
#     search_results = service.search_companies("Angular", limit=3)
#     for res in search_results:
#         print(res)

#     scrape_result = service.scrape_company_page("https://www.angular.io")
#     print(scrape_result)
