import json
import csv
from pathlib import Path
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class CUADParser:
    
    def __init__(self, data_dir: str = "data/raw"):
        self.data_dir = Path(data_dir)
        
    def load_json_dataset(self, json_path: str) -> Dict[str, Any]:
        with open(json_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def load_csv_categories(self, csv_path: str) -> List[Dict[str, str]]:
        categories = []
        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                categories.append({
                    'category': row.get('Category (incl. context and answer)', ''),
                    'description': row.get('Description', '')
                })
        return categories
    
    def parse_cuad_contracts(self, json_path: str) -> List[Dict[str, Any]]:
        data = self.load_json_dataset(json_path)
        contracts = []
        
        for contract_data in data.get('data', []):
            title = contract_data.get('title', '')
            paragraphs = contract_data.get('paragraphs', [])
            
            full_text = ""
            clauses = []
            
            for para in paragraphs:
                context = para.get('context', '')
                full_text += context + "\n\n"
                
                for qa in para.get('qas', []):
                    question = qa.get('question', '')
                    answers = qa.get('answers', [])
                    
                    clause_type = self._extract_clause_type(question)
                    
                    for answer in answers:
                        clauses.append({
                            'text': answer.get('text', ''),
                            'start': answer.get('answer_start', 0),
                            'clause_type': clause_type,
                            'question': question
                        })
            
            contracts.append({
                'title': title,
                'full_text': full_text.strip(),
                'clauses': clauses,
                'contract_type': self._infer_contract_type(title)
            })
        
        logger.info(f"Parsed {len(contracts)} contracts from CUAD dataset")
        return contracts
    
    def _extract_clause_type(self, question: str) -> str:
        question_lower = question.lower()
        
        clause_mappings = {
            'document name': 'Document Name',
            'parties': 'Parties',
            'agreement date': 'Agreement Date',
            'effective date': 'Effective Date',
            'expiration date': 'Expiration Date',
            'renewal term': 'Renewal Term',
            'notice period to terminate renewal': 'Notice to Terminate Renewal',
            'governing law': 'Governing Law',
            'most favored nation': 'Most Favored Nation',
            'non-compete': 'Non-Compete',
            'exclusivity': 'Exclusivity',
            'no-solicit of customers': 'No-Solicit of Customers',
            'no-solicit of employees': 'No-Solicit of Employees',
            'non-disparagement': 'Non-Disparagement',
            'termination for convenience': 'Termination for Convenience',
            'rofr/rofo/rofn': 'ROFR/ROFO/ROFN',
            'change of control': 'Change of Control',
            'anti-assignment': 'Anti-Assignment',
            'revenue/profit sharing': 'Revenue/Profit Sharing',
            'price restrictions': 'Price Restrictions',
            'minimum commitment': 'Minimum Commitment',
            'volume restriction': 'Volume Restriction',
            'ip ownership assignment': 'IP Ownership Assignment',
            'joint ip ownership': 'Joint IP Ownership',
            'license grant': 'License Grant',
            'non-transferable license': 'Non-Transferable License',
            'affiliate license-licensor': 'Affiliate License-Licensor',
            'affiliate license-licensee': 'Affiliate License-Licensee',
            'unlimited/all-you-can-eat-license': 'Unlimited License',
            'irrevocable or perpetual license': 'Irrevocable/Perpetual License',
            'source code escrow': 'Source Code Escrow',
            'post-termination services': 'Post-Termination Services',
            'audit rights': 'Audit Rights',
            'uncapped liability': 'Uncapped Liability',
            'cap on liability': 'Cap on Liability',
            'liquidated damages': 'Liquidated Damages',
            'warranty duration': 'Warranty Duration',
            'insurance': 'Insurance',
            'covenant not to sue': 'Covenant Not to Sue',
            'third party beneficiary': 'Third Party Beneficiary'
        }
        
        for key, value in clause_mappings.items():
            if key in question_lower:
                return value
        
        return 'Other'
    
    def _infer_contract_type(self, title: str) -> str:
        title_lower = title.lower()
        
        if 'nda' in title_lower or 'non-disclosure' in title_lower or 'confidentiality' in title_lower:
            return 'NDA'
        elif 'license' in title_lower or 'licensing' in title_lower:
            return 'License Agreement'
        elif 'service' in title_lower or 'sla' in title_lower:
            return 'Service Agreement'
        elif 'employment' in title_lower or 'employee' in title_lower:
            return 'Employment Agreement'
        elif 'vendor' in title_lower or 'supplier' in title_lower:
            return 'Vendor Agreement'
        elif 'distributor' in title_lower or 'distribution' in title_lower:
            return 'Distribution Agreement'
        elif 'partnership' in title_lower or 'joint venture' in title_lower:
            return 'Partnership Agreement'
        elif 'lease' in title_lower or 'rental' in title_lower:
            return 'Lease Agreement'
        elif 'purchase' in title_lower or 'sale' in title_lower:
            return 'Purchase Agreement'
        else:
            return 'General Commercial Agreement'
