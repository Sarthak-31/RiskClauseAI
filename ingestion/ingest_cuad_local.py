#!/usr/bin/env python3
"""
CUAD Dataset Ingestion Script - FREE LOCAL EMBEDDINGS
No OpenAI API key needed for embeddings!
"""

import argparse
import logging
from parser import CUADParser
from chunker import ClauseAwareChunker
from embedder_local import LocalContractEmbedder
from dotenv import load_dotenv
import os

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()


def main():
    parser = argparse.ArgumentParser(description='Ingest CUAD dataset with FREE local embeddings')
    parser.add_argument(
        '--json-path',
        type=str,
        required=True,
        help='Path to CUADv1.json file'
    )
    parser.add_argument(
        '--max-contracts',
        type=int,
        default=None,
        help='Maximum number of contracts to process (for testing)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=50,
        help='Batch size for embedding and storage'
    )
    parser.add_argument(
        '--qdrant-host',
        type=str,
        default=os.getenv('QDRANT_HOST', 'localhost'),
        help='Qdrant host'
    )
    parser.add_argument(
        '--qdrant-port',
        type=int,
        default=int(os.getenv('QDRANT_PORT', 6333)),
        help='Qdrant port'
    )
    
    args = parser.parse_args()
    
    logger.info("Starting CUAD dataset ingestion with FREE local embeddings...")
    logger.info(f"Parsing contracts from: {args.json_path}")
    
    # Parse CUAD dataset
    cuad_parser = CUADParser()
    contracts = cuad_parser.parse_cuad_contracts(args.json_path)
    
    if args.max_contracts:
        contracts = contracts[:args.max_contracts]
        logger.info(f"Limited to {args.max_contracts} contracts for processing")
    
    # Chunk contracts
    chunker = ClauseAwareChunker(
        chunk_size=int(os.getenv('CHUNK_SIZE', 512)),
        chunk_overlap=int(os.getenv('CHUNK_OVERLAP', 50))
    )
    
    all_chunks = []
    for i, contract in enumerate(contracts, 1):
        logger.info(f"Processing contract {i}/{len(contracts)}: {contract['title']}")
        chunks = chunker.chunk_contract(contract)
        all_chunks.extend(chunks)
    
    logger.info(f"Total chunks created: {len(all_chunks)}")
    
    # Initialize local embedder (NO API KEY NEEDED!)
    logger.info("Initializing local embedding model...")
    embedder = LocalContractEmbedder(
        qdrant_host=args.qdrant_host,
        qdrant_port=args.qdrant_port,
        collection_name=os.getenv('QDRANT_COLLECTION_NAME', 'contract_clauses'),
        model_name='all-MiniLM-L6-v2'  # Fast, free, 384-dim embeddings
    )
    
    # Create Qdrant collection
    logger.info("Initializing Qdrant collection...")
    embedder.initialize_collection()
    
    # Embed and store
    logger.info("Embedding and storing chunks...")
    embedder.embed_and_store_chunks(all_chunks, batch_size=args.batch_size)
    
    logger.info("Ingestion complete!")


if __name__ == "__main__":
    main()
