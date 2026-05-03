from typing import Dict, Any, List
import json
import logging
from openai import OpenAI, AzureOpenAI
from app.prompts.agent_prompts import RISK_REVIEW_PROMPT

logger = logging.getLogger(__name__)


class RiskReviewAgent:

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

        self.risk_keywords = {
            'high': [
                'unlimited liability',
                'uncapped',
                'sole discretion',
                'without limitation',
                'perpetual',
                'irrevocable',
                'automatic renewal',
                'no right to terminate'
            ],
            'medium': [
                'indemnify',
                'hold harmless',
                'at will',
                'reasonable efforts',
                'material breach',
                'liquidated damages'
            ]
        }

    def review_clause(self,
                      clause_text: str,
                      clause_type: str,
                      similar_clauses: List[Dict[str, Any]] = None) -> Dict[str, Any]:

        similar_clauses_text = ""
        if similar_clauses:
            similar_clauses_text = "\n\n".join([
                f"Example {i+1} (Score: {clause.get('score', 0):.2f}):\n{clause.get('text', '')}"
                for i, clause in enumerate(similar_clauses[:3])
            ])

        prompt = RISK_REVIEW_PROMPT.format(
            clause_text=clause_text,
            clause_type=clause_type,
            similar_clauses=similar_clauses_text or "No similar clauses available for comparison"
        )

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a legal risk assessment expert. Always respond with valid JSON."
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

            keyword_risks = self._detect_keyword_risks(clause_text)
            if keyword_risks:
                result['keyword_alerts'] = keyword_risks

            logger.info(
                f"Risk assessment completed: {result.get('risk_level', 'unknown')} risk")

            return result

        except Exception as e:
            logger.error(f"Error in risk review: {str(e)}")
            return {
                "risk_level": "unknown",
                "risk_factors": [],
                "error": str(e)
            }

    def _detect_keyword_risks(self, text: str) -> List[Dict[str, str]]:

        text_lower = text.lower()
        detected_risks = []

        for severity, keywords in self.risk_keywords.items():
            for keyword in keywords:
                if keyword in text_lower:
                    detected_risks.append({
                        'keyword': keyword,
                        'severity': severity,
                        'context': self._extract_context(text, keyword)
                    })

        return detected_risks

    def _extract_context(self, text: str, keyword: str, window: int = 100) -> str:

        text_lower = text.lower()
        keyword_lower = keyword.lower()

        pos = text_lower.find(keyword_lower)
        if pos == -1:
            return ""

        start = max(0, pos - window)
        end = min(len(text), pos + len(keyword) + window)

        context = text[start:end]
        if start > 0:
            context = "..." + context
        if end < len(text):
            context = context + "..."

        return context

    def aggregate_risks(self, risk_assessments: List[Dict[str, Any]]) -> Dict[str, Any]:

        risk_counts = {'low': 0, 'medium': 0, 'high': 0, 'critical': 0}
        all_risk_factors = []

        for assessment in risk_assessments:
            risk_level = assessment.get('risk_level', 'low')
            if risk_level in risk_counts:
                risk_counts[risk_level] += 1

            risk_factors = assessment.get('risk_factors', [])
            all_risk_factors.extend(risk_factors)

        if risk_counts['critical'] > 0:
            overall_risk = 'critical'
        elif risk_counts['high'] > 2:
            overall_risk = 'high'
        elif risk_counts['high'] > 0 or risk_counts['medium'] > 3:
            overall_risk = 'medium'
        else:
            overall_risk = 'low'

        return {
            'overall_risk_level': overall_risk,
            'risk_distribution': risk_counts,
            'total_risks_identified': len(all_risk_factors),
            'critical_issues': [
                rf for rf in all_risk_factors
                if rf.get('severity') in ['high', 'critical']
            ]
        }
