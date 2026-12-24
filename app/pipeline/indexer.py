from chonkie import RecursiveChunker, OverlapRefinery, EmbeddingsRefinery
from app.connectors.base import user_input

chunker = RecursiveChunker(
    tokenizer="cl100k_base",
    chunk_size=500,
)
overlap = OverlapRefinery(
    tokenizer="cl100k_base",
    context_size=60,
    method="prefix",
    merge=True,
)
embedder = EmbeddingsRefinery(embedding_model="BAAI/bge-m3")

docs = user_input if isinstance(user_input, list) else [user_input]
batched_chunks = chunker.chunk_batch(docs)

# Agar single doc pass kiya ho to flat list normalize kar lo
if batched_chunks and not isinstance(batched_chunks[0], list):
    batched_chunks = [batched_chunks]

all_chunks = []
for doc_chunks in batched_chunks:
    doc_chunks = overlap.refine(doc_chunks)
    doc_chunks = embedder.refine(doc_chunks)
    all_chunks.extend(doc_chunks)

print(f"Total chunks created: {len(all_chunks)}")
print("Sample vector length:", len(all_chunks[0].embedding))
