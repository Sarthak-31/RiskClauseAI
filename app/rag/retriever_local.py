from typing import List, Dict, Any, Optional
import logging
from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

class LocalContractRetriever:
    """
    Contract retriever using FREE local embeddings
    No OpenAI API key needed!
    """
    
    def __init__(self,
                 qdrant_host: str = "localhost",
                 qdrant_port: int = 6333,
                 collection_name: str = "contract_clauses",
                 model_name: str = "all-MiniLM-L6-v2"):
        
        logger.info(f"Loading local embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.qdrant_client = QdrantClient(host=qdrant_host, port=qdrant_port)
        self.collection_name = collection_name
    
    def retrieve_relevant_clauses(self,
                                  query: str,
                                  top_k: int = 10,
                                  clause_types: Optional[List[str]] = None,
                                  contract_type: Optional[str] = None,
                                  min_score: float = 0.7) -> List[Dict[str, Any]]:
        
        query_embedding = self._generate_embedding(query)
        
        search_filter = self._build_filter(clause_types, contract_type)
        
        search_results = self.qdrant_client.search(
            collection_name=self.collection_name,
            query_vector=query_embedding,
            limit=top_k,
            query_filter=search_filter,
            score_threshold=min_score
        )
        
        results = []
        for result in search_results:
            results.append({
                'text': result.payload.get('text', ''),
                'score': result.score,
                'contract_title': result.payload.get('contract_title', ''),
                'contract_type': result.payload.get('contract_type', ''),
                'clause_type': result.payload.get('clause_type', ''),
                'section_heading': result.payload.get('section_heading', '')
            })
        
        logger.info(f"Retrieved {len(results)} relevant clauses for query")
        return results
    
    def retrieve_by_clause_type(self,
                                clause_type: str,
                                limit: int = 20) -> List[Dict[str, Any]]:
        
        scroll_result = self.qdrant_client.scroll(
            collection_name=self.collection_name,
            scroll_filter={
                "must": [
                    {
                        "key": "clause_type",
                        "match": {"value": clause_type}
                    }
                ]
            },
            limit=limit
        )
        
        results = []
        for point in scroll_result[0]:
            results.append({
                'text': point.payload.get('text', ''),
                'contract_title': point.payload.get('contract_title', ''),
                'contract_type': point.payload.get('contract_type', ''),
                'clause_type': point.payload.get('clause_type', ''),
                'section_heading': point.payload.get('section_heading', '')
            })
        
        return results
    
    def _generate_embedding(self, text: str) -> List[float]:
        """Generate embedding locally - FREE!"""
        embedding = self.model.encode(text)
        return embedding.tolist()
    
    def _build_filter(self,
                     clause_types: Optional[List[str]] = None,
                     contract_type: Optional[str] = None) -> Optional[Dict]:
        
        if not clause_types and not contract_type:
            return None
        
        must_conditions = []
        
        if clause_types:
            must_conditions.append({
                "key": "clause_type",
                "match": {"any": clause_types}
            })
        
        if contract_type:
            must_conditions.append({
                "key": "contract_type",
                "match": {"value": contract_type}
            })
        
        return {"must": must_conditions} if must_conditions else None
