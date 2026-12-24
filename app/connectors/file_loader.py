from markitdown import MarkItDown
from app.core.config import A


class FileLoader:
    def __init__(self) -> None:
        self.md = MarkItDown()

    def load(self, source: str) -> str:
        try:
            result = self.md.convert(source)
            return result.text_content
        except Exception as e:
            A.logger.error("Error occurred while converting source to markdown: %s", e)
            raise


def run_cli() -> None:
    loader = FileLoader()
    #while True:
    #   try:
    #      source = input("Enter the source (PDF, Text, Web) or 'exit': ").strip()
    #       if source.lower() == "exit":
    #            break
    #        markdown_text = loader.load(source)
    #        print("Converted Markdown:\n", markdown_text)
    #    except Exception:
    #        print("An error occurred. Please check the logs for more details.")


if __name__ == "__main__":
    run_cli()