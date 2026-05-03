from typing import List, Dict, Any
import logging
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
import uuid

logger = logging.getLogger(__name__)


class LocalContractEmbedder:
    """
    Free local embeddings using Sentence Transformers
    No API key needed!
    """

    def __init__(self,
                 qdrant_host: str = "localhost",
                 qdrant_port: int = 6333,
                 collection_name: str = "contract_clauses",
                 model_name: str = "all-MiniLM-L6-v2"):

        # Load local embedding model (downloads once, ~90MB)
        logger.info(f"Loading local embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)

        self.qdrant_client = QdrantClient(host=qdrant_host, port=qdrant_port)
        self.collection_name = collection_name
        self.embedding_dimension = self.model.get_sentence_embedding_dimension()

        logger.info(f"Embedding dimension: {self.embedding_dimension}")

    def initialize_collection(self):
        collections = self.qdrant_client.get_collections().collections
        collection_names = [c.name for c in collections]

        if self.collection_name in collection_names:
            # Delete existing collection to avoid dimension mismatch
            logger.warning(
                f"Collection {self.collection_name} exists. Deleting and recreating with {self.embedding_dimension} dimensions...")
            self.qdrant_client.delete_collection(self.collection_name)
            logger.info(f"Deleted old collection: {self.collection_name}")

        # Create new collection
        self.qdrant_client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.embedding_dimension,
                distance=Distance.COSINE
            )
        )
        logger.info(
            f"Created Qdrant collection: {self.collection_name} with dimension {self.embedding_dimension}")

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings locally - FREE!"""
        embeddings = self.model.encode(texts, show_progress_bar=True)
        return embeddings.tolist()

    def embed_and_store_chunks(self, chunks: List[Dict[str, Any]], batch_size: int = 50):
        logger.info(f"Embedding and storing {len(chunks)} chunks...")

        total_batches = (len(chunks) + batch_size - 1) // batch_size

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            batch_num = i // batch_size + 1

            texts = [chunk['text'] for chunk in batch]
            embeddings = self.generate_embeddings(texts)

            points = []
            for chunk, embedding in zip(batch, embeddings):
                metadata = chunk.get('metadata', {})
                point = PointStruct(
                    id=str(uuid.uuid4()),
                    vector=embedding,
                    payload={
                        'text': chunk['text'],
                        'contract_title': metadata.get('contract_title', 'Unknown'),
                        'contract_type': metadata.get('contract_type', 'Unknown'),
                        'clause_type': metadata.get('clause_type', 'General'),
                        'chunk_index': metadata.get('chunk_index', 0)
                    }
                )
                points.append(point)

            self.qdrant_client.upsert(
                collection_name=self.collection_name,
                points=points
            )

            logger.info(f"Stored batch {batch_num}/{total_batches}")

        logger.info(f"Successfully embedded and stored {len(chunks)} chunks")
