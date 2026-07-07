import requests

class BaseScraper:
    def fetch(self, url: str, timeout: int = 10) -> str:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        return response.text
