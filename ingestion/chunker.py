import re
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class ClauseAwareChunker:
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        self.section_patterns = [
            r'^(?:ARTICLE|SECTION|CLAUSE)\s+[IVX\d]+[\.:]',
            r'^\d+\.\s+[A-Z]',
            r'^[A-Z][A-Z\s]{3,}:',
        ]
    
    def chunk_contract(self, contract: Dict[str, Any]) -> List[Dict[str, Any]]:
        full_text = contract['full_text']
        title = contract['title']
        contract_type = contract['contract_type']
        
        sections = self._detect_sections(full_text)
        
        if sections:
            chunks = self._chunk_by_sections(sections, title, contract_type)
        else:
            chunks = self._chunk_by_clauses(contract)
        
        logger.info(f"Created {len(chunks)} chunks for contract: {title}")
        return chunks
    
    def _detect_sections(self, text: str) -> List[Dict[str, str]]:
        lines = text.split('\n')
        sections = []
        current_section = None
        current_content = []
        
        for line in lines:
            is_heading = False
            
            for pattern in self.section_patterns:
                if re.match(pattern, line.strip(), re.IGNORECASE):
                    is_heading = True
                    break
            
            if is_heading:
                if current_section:
                    sections.append({
                        'heading': current_section,
                        'content': '\n'.join(current_content).strip()
                    })
                current_section = line.strip()
                current_content = []
            else:
                current_content.append(line)
        
        if current_section:
            sections.append({
                'heading': current_section,
                'content': '\n'.join(current_content).strip()
            })
        
        return sections
    
    def _chunk_by_sections(self, sections: List[Dict[str, str]], 
                          title: str, contract_type: str) -> List[Dict[str, Any]]:
        chunks = []
        
        for idx, section in enumerate(sections):
            heading = section['heading']
            content = section['content']
            
            if len(content) <= self.chunk_size:
                chunks.append({
                    'text': f"{heading}\n{content}",
                    'metadata': {
                        'contract_title': title,
                        'contract_type': contract_type,
                        'section_heading': heading,
                        'chunk_index': idx,
                        'clause_type': self._infer_clause_type_from_heading(heading)
                    }
                })
            else:
                sub_chunks = self._split_large_section(content, heading)
                for sub_idx, sub_chunk in enumerate(sub_chunks):
                    chunks.append({
                        'text': f"{heading}\n{sub_chunk}",
                        'metadata': {
                            'contract_title': title,
                            'contract_type': contract_type,
                            'section_heading': heading,
                            'chunk_index': f"{idx}.{sub_idx}",
                            'clause_type': self._infer_clause_type_from_heading(heading)
                        }
                    })
        
        return chunks
    
    def _chunk_by_clauses(self, contract: Dict[str, Any]) -> List[Dict[str, Any]]:
        chunks = []
        clauses = contract.get('clauses', [])
        
        if not clauses:
            return self._fallback_chunking(contract)
        
        for idx, clause in enumerate(clauses):
            clause_text = clause.get('text', '')
            
            if len(clause_text) > 50:
                chunks.append({
                    'text': clause_text,
                    'metadata': {
                        'contract_title': contract['title'],
                        'contract_type': contract['contract_type'],
                        'clause_type': clause.get('clause_type', 'Other'),
                        'chunk_index': idx
                    }
                })
        
        return chunks
    
    def _fallback_chunking(self, contract: Dict[str, Any]) -> List[Dict[str, Any]]:
        text = contract['full_text']
        chunks = []
        
        sentences = re.split(r'(?<=[.!?])\s+', text)
        current_chunk = ""
        chunk_idx = 0
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += sentence + " "
            else:
                if current_chunk:
                    chunks.append({
                        'text': current_chunk.strip(),
                        'metadata': {
                            'contract_title': contract['title'],
                            'contract_type': contract['contract_type'],
                            'chunk_index': chunk_idx,
                            'clause_type': 'General'
                        }
                    })
                    chunk_idx += 1
                current_chunk = sentence + " "
        
        if current_chunk:
            chunks.append({
                'text': current_chunk.strip(),
                'metadata': {
                    'contract_title': contract['title'],
                    'contract_type': contract['contract_type'],
                    'chunk_index': chunk_idx,
                    'clause_type': 'General'
                }
            })
        
        return chunks
    
    def _split_large_section(self, content: str, heading: str) -> List[str]:
        sentences = re.split(r'(?<=[.!?])\s+', content)
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += sentence + " "
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = sentence + " "
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def _infer_clause_type_from_heading(self, heading: str) -> str:
        heading_lower = heading.lower()
        
        if 'termination' in heading_lower:
            return 'Termination'
        elif 'liability' in heading_lower or 'indemnit' in heading_lower:
            return 'Liability/Indemnity'
        elif 'payment' in heading_lower or 'fee' in heading_lower or 'price' in heading_lower:
            return 'Payment Terms'
        elif 'confidential' in heading_lower:
            return 'Confidentiality'
        elif 'warranty' in heading_lower or 'representation' in heading_lower:
            return 'Warranties'
        elif 'intellectual property' in heading_lower or 'ip' in heading_lower:
            return 'IP Rights'
        elif 'dispute' in heading_lower or 'arbitration' in heading_lower:
            return 'Dispute Resolution'
        elif 'governing law' in heading_lower:
            return 'Governing Law'
        else:
            return 'General'
