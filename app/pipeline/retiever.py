import weaviate
from weaviate.classes.config import Configure, Property, DataType, Tokenization
from weaviate.classes.query import Filter
from weaviate.util import generate_uuid5

COLLECTION = "daksh-a-rag"

def ensure_collection(client: weaviate.WeaviateClient):
    if client.collections.exists(COLLECTION):
        return client.collections.get(COLLECTION)
    return client.collections.create(
        name=COLLECTION,
        vector_config=Configure.Vectors.self_provided(),
        properties=[
            Property(name="doc_id", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
            Property(name="chunk_id", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
            Property(name="source_type", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
            Property(name="modality", data_type=DataType.TEXT, tokenization=Tokenization.FIELD),
            Property(name="body", data_type=DataType.TEXT),
        ],
    )

def save_chunks(client, parent_id: str, source_type: str, all_chunks, modality: str = "text"):
    col = ensure_collection(client)
    col.data.delete_many(where=Filter.by_property("doc_id").equal(parent_id))
    with col.batch.dynamic() as batch:
        for idx, ch in enumerate(all_chunks):
            cid = f"{parent_id}#{idx}"
            batch.add_object(
                properties={
                    "doc_id": parent_id,
                    "chunk_id": cid,
                    "source_type": source_type,
                    "modality": modality,
                    "body": ch.text,
                },
                uuid=generate_uuid5(cid),
                vector=[float(x) for x in ch.embedding],
            )




from sentence_transformers import SentenceTransformer
from weaviate.classes.query import Filter, MetadataQuery

query_model = SentenceTransformer("BAAI/bge-m3")

def retrieve(
    client: weaviate.WeaviateClient,
    user_query: str,
    top_k: int = 6,
    source_type: str | None = None,
    doc_id: str | None = None,
    alpha: float = 0.6,
) -> list[dict]:
    col = client.collections.get(COLLECTION)
    q_vec = query_model.encode(user_query, normalize_embeddings=True).tolist()

    filters = []
    if source_type:
        filters.append(Filter.by_property("source_type").equal(source_type))
    if doc_id:
        filters.append(Filter.by_property("doc_id").equal(doc_id))

    where = Filter.all_of(filters) if len(filters) > 1 else (filters[0] if filters else None)

    res = col.query.hybrid(
        query=user_query,
        vector=q_vec,
        alpha=alpha,
        filters=where,
        limit=top_k,
        return_metadata=MetadataQuery(score=True),
    )

    return [
        {
            "chunk_id": obj.properties["chunk_id"],
            "doc_id": obj.properties["doc_id"],
            "source_type": obj.properties["source_type"],
            "text": obj.properties["body"],
            "score": obj.metadata.score,
        }
        for obj in res.objects
    ]
