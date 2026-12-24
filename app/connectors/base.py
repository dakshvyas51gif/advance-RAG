from app.connectors import web_loader 
from app.core.config import A
from app.connectors import file_loader
from app.connectors.api import APIConnector

data_list = ['web:<sha256(normalized_url)[:16]>','api:orders:<record_id>','doc:<sha256(file_bytes)[:16]>']

user_input = input("Enter the source (web, api, doc) or 'exit': ").strip()
if user_input.lower() == "exit":
    exit()
else :
    if user_input.startswith("web:"):
        url = user_input[4:]
        result = web_loader.scrape_any_url(url)
        print(result)
    elif user_input.startswith("api:"):
        record_id = user_input[4:]
        api_connector = APIConnector(f"https://jsonplaceholder.typicode.com/posts/{record_id}")
        data = api_connector.get_data()
        print(data)
    elif user_input.startswith("doc:"):
        file_path = user_input[4:]
        loader = file_loader.FileLoader()
        markdown_text = loader.load(file_path)
        print("Converted Markdown:\n", markdown_text)
    else:
        print("Invalid input. Please enter a valid source.")