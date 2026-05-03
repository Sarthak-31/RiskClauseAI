from typing import Dict, Any, List
import json
import logging
from openai import OpenAI, AzureOpenAI
from app.prompts.agent_prompts import CLAUSE_DETECTION_PROMPT

logger = logging.getLogger(__name__)


class ClauseDetectionAgent:

    def __init__(self, openai_api_key: str, model: str = "gpt-4-turbo-preview",
                 use_azure: bool = False, azure_endpoint: str = None,
                 azure_deployment: str = None, azure_api_version: str = "2024-02-15-preview"):
        if use_azure and azure_endpoint:
            self.client = AzureOpenAI(
                api_key=openai_api_key,
                azure_endpoint=azure_endpoint,
                api_version=azure_api_version
            )
            self.model = azure_deployment
        else:
            self.client = OpenAI(api_key=openai_api_key)
            self.model = model

    def detect_clauses(self, contract_text: str) -> Dict[str, Any]:

        prompt = CLAUSE_DETECTION_PROMPT.format(contract_text=contract_text)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal clause detection expert. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.3,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            logger.info(f"Detected {len(result.get('clauses', []))} clauses")

            return result

        except Exception as e:
            logger.error(f"Error in clause detection: {str(e)}")
            return {"clauses": [], "error": str(e)}

    def categorize_clauses(self, clauses: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:

        categorized = {}

        for clause in clauses:
            clause_type = clause.get('type', 'Other')

            if clause_type not in categorized:
                categorized[clause_type] = []

            categorized[clause_type].append(clause)

        return categorized

    def extract_key_terms(self, contract_text: str) -> Dict[str, Any]:

        prompt = f"""Extract the following key information from this contract:
        
1. Parties involved
2. Effective date
3. Expiration date
4. Governing law
5. Key obligations

Contract:
{contract_text}

Respond in JSON format with keys: parties, effective_date, expiration_date, governing_law, key_obligations
"""

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal document analyzer. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )

            return json.loads(response.choices[0].message.content)

        except Exception as e:
            logger.error(f"Error extracting key terms: {str(e)}")
            return {}
