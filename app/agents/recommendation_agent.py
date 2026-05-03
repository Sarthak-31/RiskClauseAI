from typing import Dict, Any, List
import json
import logging
from openai import OpenAI, AzureOpenAI
from app.prompts.agent_prompts import RECOMMENDATION_PROMPT

logger = logging.getLogger(__name__)


class RecommendationAgent:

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

    def generate_recommendations(self,
                                 clause_text: str,
                                 risk_assessment: Dict[str, Any]) -> Dict[str, Any]:

        risk_summary = json.dumps(risk_assessment, indent=2)

        prompt = RECOMMENDATION_PROMPT.format(
            clause_text=clause_text,
            risk_assessment=risk_summary
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal contract advisor. Always respond with valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.4,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            logger.info(
                f"Generated {len(result.get('recommendations', []))} recommendations")

            return result

        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}")
            return {
                "recommendations": [],
                "error": str(e)
            }

    def prioritize_recommendations(self,
                                   recommendations: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:

        prioritized = {
            'high': [],
            'medium': [],
            'low': []
        }

        for rec in recommendations:
            priority = rec.get('priority', 'medium')
            if priority in prioritized:
                prioritized[priority].append(rec)

        return prioritized

    def generate_action_plan(self,
                             all_recommendations: List[Dict[str, Any]],
                             risk_level: str) -> Dict[str, Any]:

        prioritized = self.prioritize_recommendations(all_recommendations)

        action_plan = {
            'immediate_actions': [],
            'short_term_actions': [],
            'long_term_actions': [],
            'approval_required': False
        }

        if risk_level in ['high', 'critical']:
            action_plan['approval_required'] = True
            action_plan['immediate_actions'] = prioritized['high']

        action_plan['short_term_actions'] = prioritized['medium']
        action_plan['long_term_actions'] = prioritized['low']

        return action_plan

    def generate_safer_alternatives(self, clause_type: str) -> Dict[str, str]:

        templates = {
            'Termination': """
Either party may terminate this Agreement upon [30/60/90] days' written notice to the other party. 
In the event of a material breach, the non-breaching party may terminate immediately upon written 
notice if the breach is not cured within [15/30] days of notification.
            """,

            'Liability/Indemnity': """
Each party's liability under this Agreement shall be limited to [direct damages/actual damages sustained], 
not to exceed [the fees paid in the 12 months preceding the claim/a specified dollar amount]. 
Neither party shall be liable for indirect, incidental, consequential, or punitive damages.
            """,

            'Payment Terms': """
Payment shall be due within [30/45/60] days of invoice date. Late payments shall accrue interest 
at the rate of [1.5%] per month or the maximum rate permitted by law, whichever is less. 
Client may dispute invoices in good faith within [10/15] days of receipt.
            """,

            'Confidentiality': """
Each party agrees to maintain the confidentiality of the other party's Confidential Information 
for a period of [3/5] years from the date of disclosure. This obligation shall not apply to 
information that: (a) is publicly available, (b) was rightfully known prior to disclosure, 
(c) is independently developed, or (d) is required to be disclosed by law.
            """,

            'Auto-Renewal': """
This Agreement shall automatically renew for successive [1-year] terms unless either party 
provides written notice of non-renewal at least [60/90] days prior to the end of the then-current term.
            """
        }

        return {
            'clause_type': clause_type,
            'template': templates.get(clause_type, 'No standard template available'),
            'key_protections': self._get_key_protections(clause_type)
        }

    def _get_key_protections(self, clause_type: str) -> List[str]:

        protections = {
            'Termination': [
                'Mutual termination rights',
                'Reasonable notice period',
                'Termination for cause with cure period',
                'Clear termination procedures'
            ],
            'Liability/Indemnity': [
                'Mutual indemnification',
                'Liability caps',
                'Exclusion of consequential damages',
                'Insurance requirements'
            ],
            'Payment Terms': [
                'Clear payment schedule',
                'Reasonable payment terms',
                'Dispute resolution for invoices',
                'Limited late payment penalties'
            ],
            'Confidentiality': [
                'Defined confidential information',
                'Standard exceptions',
                'Limited duration',
                'Return/destruction obligations'
            ],
            'Auto-Renewal': [
                'Advance notice requirement',
                'Reasonable renewal terms',
                'Right to opt-out',
                'Clear renewal process'
            ]
        }

        return protections.get(clause_type, [])
