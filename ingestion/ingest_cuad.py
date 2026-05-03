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

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description='Ingest CUAD dataset into Qdrant')
    parser.add_argument(
        '--json-path',
        type=str,
        required=True,
        help='Path to CUAD JSON file (e.g., CUADv1.json)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=100,
        help='Batch size for embedding and storage'
    )
    parser.add_argument(
        '--max-contracts',
        type=int,
        default=None,
        help='Maximum number of contracts to process (for testing)'
    )

    args = parser.parse_args()

    logger.info("Starting CUAD dataset ingestion...")

    cuad_parser = CUADParser()
    logger.info(f"Parsing contracts from: {args.json_path}")
    contracts = cuad_parser.parse_cuad_contracts(args.json_path)

    if args.max_contracts:
        contracts = contracts[:args.max_contracts]
        logger.info(
            f"Limited to {args.max_contracts} contracts for processing")

    chunker = ClauseAwareChunker(
        chunk_size=int(os.getenv('CHUNK_SIZE', 512)),
        chunk_overlap=int(os.getenv('CHUNK_OVERLAP', 50))
    )

    all_chunks = []
    for idx, contract in enumerate(contracts, 1):
        logger.info(
            f"Processing contract {idx}/{len(contracts)}: {contract['title']}")
        chunks = chunker.chunk_contract(contract)
        all_chunks.extend(chunks)

    logger.info(f"Total chunks created: {len(all_chunks)}")

    logger.info("Initializing local embedding model...")
    embedder = LocalContractEmbedder(
        qdrant_host=os.getenv('QDRANT_HOST', 'localhost'),
        qdrant_port=int(os.getenv('QDRANT_PORT', 6333)),
        collection_name=os.getenv(
            'QDRANT_COLLECTION_NAME', 'contract_clauses'),
        model_name='all-MiniLM-L6-v2'  # Free local model
    )

    logger.info("Initializing Qdrant collection...")
    embedder.initialize_collection()

    logger.info("Embedding and storing chunks...")
    embedder.embed_and_store_chunks(all_chunks, batch_size=args.batch_size)

    logger.info("Ingestion complete!")
    logger.info(f"Processed {len(contracts)} contracts")
    logger.info(f"Created and stored {len(all_chunks)} chunks")


if __name__ == "__main__":
    main()
