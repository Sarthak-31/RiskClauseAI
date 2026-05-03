from typing import List, Dict, Any
import logging
from openai import OpenAI
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import uuid

logger = logging.getLogger(__name__)


class ContractEmbedder:

    def __init__(self,
                 openai_api_key: str,
                 qdrant_host: str = "localhost",
                 qdrant_port: int = 6333,
                 collection_name: str = "contract_clauses",
                 embedding_model: str = "text-embedding-3-small"):

        self.openai_client = OpenAI(api_key=openai_api_key)
        self.qdrant_client = QdrantClient(host=qdrant_host, port=qdrant_port)
        self.collection_name = collection_name
        self.embedding_model = embedding_model
        self.embedding_dimension = 1536

    def initialize_collection(self):
        collections = self.qdrant_client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.collection_name not in collection_names:
            self.qdrant_client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=self.embedding_dimension,
                    distance=Distance.COSINE
                )
            )
            logger.info(f"Created Qdrant collection: {self.collection_name}")
        else:
            logger.info(f"Collection {self.collection_name} already exists")

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        response = self.openai_client.embeddings.create(
            model=self.embedding_model,
            input=texts
        )

        embeddings = [item.embedding for item in response.data]
        return embeddings

    def embed_and_store_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 100):
        total_chunks = len(chunks)
        logger.info(f"Embedding and storing {total_chunks} chunks...")

        for i in range(0, total_chunks, batch_size):
            batch = chunks[i:i + batch_size]
            texts = [chunk['text'] for chunk in batch]

            embeddings = self.generate_embeddings(texts)

            points = []
            for idx, (chunk, embedding) in enumerate(zip(batch, embeddings)):
                point_id = str(uuid.uuid4())

                payload = {
                    'text': chunk['text'],
                    'contract_title': chunk['metadata'].get('contract_title', ''),
                    'contract_type': chunk['metadata'].get('contract_type', ''),
                    'clause_type': chunk['metadata'].get('clause_type', ''),
                    'chunk_index': str(chunk['metadata'].get('chunk_index', idx)),
                    'section_heading': chunk['metadata'].get('section_heading', '')
                }

                points.append(
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                )

            self.qdrant_client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(
                f"Stored batch {i//batch_size + 1}/{(total_chunks + batch_size - 1)//batch_size}")

        logger.info(f"Successfully embedded and stored {total_chunks} chunks")

    def search_similar_clauses(self,
                               query: str,
                               limit: int = 5,
                               clause_type_filter: str = None,
                               contract_type_filter: str = None) -> List[Dict[str, Any]]:

        query_embedding = self.generate_embeddings([query])[0]

        search_filter = None
        if clause_type_filter or contract_type_filter:
            must_conditions = []

            if clause_type_filter:
                must_conditions.append({
                    "key": "clause_type",
                    "match": {"value": clause_type_filter}
                })

            if contract_type_filter:
                must_conditions.append({
                    "key": "contract_type",
                    "match": {"value": contract_type_filter}
                })

            search_filter = {"must": must_conditions}

        search_results = self.qdrant_client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=limit,
            query_filter=search_filter
        )

        results = []
        for result in search_results:
            results.append({
                'text': result.payload.get('text', ''),
                'score': result.score,
                'metadata': {
                    'contract_title': result.payload.get('contract_title', ''),
                    'contract_type': result.payload.get('contract_type', ''),
                    'clause_type': result.payload.get('clause_type', ''),
                    'section_heading': result.payload.get('section_heading', '')
                }
            })

        return results
