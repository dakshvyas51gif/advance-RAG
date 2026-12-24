import json 
from playwright.sync_api import sync_playwright
import trafilatura
from bs4 import BeautifulSoup
from app.core.config import A

class WebLoader:
    def __init__(self, url):
        self.url = url
        self.html_content = None
        self.error = None

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
                )
                page = context.new_page()

                try:
                    page.goto(self.url, timeout=60000, wait_until="networkidle")
                    page.wait_for_timeout(2000)  # Extra JS load hone ke liye
                    self.html_content = page.content()
                except Exception as e:
                    A.logger.error(f"Page load nahi ho paya: {str(e)}")
                    self.error = f"Page load nahi ho paya: {str(e)}"
                finally:
                    browser.close()
        except Exception as e:
            A.logger.error(f"Browser start nahi ho paya: {str(e)}")
            self.error = f"Browser start nahi ho paya: {str(e)}"

    def extract(self):
        if self.error or not self.html_content:
            return {"url": self.url, "error": self.error or "HTML content empty hai"}

        # 2. Trafilatura se main readable text nikalna (bina ads/menu ke)
        clean_text = trafilatura.extract(self.html_content, include_links=True, include_tables=True)

        # 3. BeautifulSoup se structured details (Title, Headings, Links) nikalna
        soup = BeautifulSoup(self.html_content, "html.parser")

        title = soup.title.string.strip() if soup.title and soup.title.string else "No Title"
        headings = [h.get_text(strip=True) for h in soup.find_all(["h1", "h2", "h3"]) if h.get_text(strip=True)]
        links = list(set([a["href"] for a in soup.find_all("a", href=True) if a["href"].startswith("http")]))

        result = {
            "url": self.url,
            "title": title,
            "headings": headings[:15],  # Top 15 headings
            "main_content": clean_text,
            "external_links_count": len(links),
            "sample_links": links[:10]
        }

        return result


def scrape_any_url(url):
    loader = WebLoader(url)
    return loader.extract()


# --- Run Karne Ke Liye ---
if __name__ == "__main__":
    """target_url = input("Koi bhi URL enter karein: ").strip()
    data = scrape_any_url(target_url)

    # Output ko JSON file mein save karna
    with open("scraped_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

    print("\nData successfully 'scraped_data.json' mein save ho gaya hai!")
    print("Title:", data.get("title"))"""