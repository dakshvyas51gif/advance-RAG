from chonkie import RecursiveChunker
from app.connectors.base import user_input
chunker = RecursiveChunker(
    tokenizer="cl100k_base",
    chunk_size=500,
)

docs = [user_input]

all_chunks = chunker.chunk_batch(docs)
#print("total chuker :-", all_chunks)
#print(f"Total chunks created: {len(all_chunks)}")
