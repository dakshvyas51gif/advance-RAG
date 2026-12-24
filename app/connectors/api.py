import json
import requests
from urllib.parse import urlparse
from requests.exceptions import HTTPError, RequestException, Timeout
from app.core.config import A


class APIConnector:
    def __init__(self, url, timeout=5):
        self.url = url
        self.timeout = timeout
        self.response_data = None
        self.error = None

        try:
            # Sirf HTTP/HTTPS API URLs allow karenge
            parsed_url = urlparse(self.url)
            if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
                raise ValueError("Valid HTTP/HTTPS URL enter karein.")

            # timeout=5 ka matlab 5 second se zyada wait nahi karega
            with requests.get(self.url, timeout=self.timeout) as response:

                # Agar 404 ya 500 error aaye toh except block mein jayega
                response.raise_for_status()

                # API response ko JSON mein convert karna
                try:
                    self.response_data = response.json()
                except ValueError:
                    A.logger.error("Response valid JSON nahi hai.")
                    self.error = "Response valid JSON nahi hai."

        except Timeout:
            A.logger.error("Request time out ho gayi! Server slow hai.")
            self.error = "Request time out ho gayi! Server slow hai."
        except HTTPError as err:
            A.logger.error("HTTP error aaya: %s", err)
            self.error = f"HTTP error aaya: {err}"
        except ValueError as err:
            A.logger.error("Invalid API URL: %s", err)
            self.error = str(err)
        except RequestException as e:
            A.logger.error("Koi aur network error: %s", e)
            self.error = f"Koi aur network error: {e}"

    def get_data(self):
        if self.error:
            return {"url": self.url, "error": self.error}
        return {"url": self.url, "data": self.response_data}


def run_cli() -> None:
    try:
        connector = APIConnector(
            "https://jsonplaceholder.typicode.com/posts/1",
            timeout=5
        )
        result = connector.get_data()
        readable_formatted_data = json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
        print(readable_formatted_data)

    except Exception as e:
        A.logger.error("API test run nahi ho paya: %s", e)
        print("API test run nahi ho paya. Logs check karein.")


if __name__ == "__main__":
    run_cli()
