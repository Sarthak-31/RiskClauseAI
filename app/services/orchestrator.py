from typing import Dict, Any, List, Optional
import logging
from app.agents.clause_detector import ClauseDetectionAgent
from app.agents.risk_reviewer import RiskReviewAgent
from app.agents.recommendation_agent import RecommendationAgent
from app.rag.retriever_local import LocalContractRetriever
from app.mcp_tools.approval_request import ApprovalRequestTool
from app.mcp_tools.report_generator import ReportGeneratorTool
from app.services.cache import CacheService
from app.config import settings
import hashlib
import json

logger = logging.getLogger(__name__)


class ContractReviewOrchestrator:

    def __init__(self, db_session):
        agent_api_key = settings.AZURE_OPENAI_API_KEY if settings.USE_AZURE_OPENAI else settings.OPENAI_API_KEY

        self.clause_detector = ClauseDetectionAgent(
            openai_api_key=agent_api_key,
            model=settings.LLM_MODEL,
            use_azure=settings.USE_AZURE_OPENAI,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            azure_api_version=settings.AZURE_OPENAI_API_VERSION
        )

        self.risk_reviewer = RiskReviewAgent(
            openai_api_key=agent_api_key,
            model=settings.LLM_MODEL,
            use_azure=settings.USE_AZURE_OPENAI,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            azure_api_version=settings.AZURE_OPENAI_API_VERSION
        )

        self.recommendation_agent = RecommendationAgent(
            openai_api_key=agent_api_key,
            model=settings.LLM_MODEL,
            use_azure=settings.USE_AZURE_OPENAI,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            azure_deployment=settings.AZURE_OPENAI_DEPLOYMENT,
            azure_api_version=settings.AZURE_OPENAI_API_VERSION
        )

        self.retriever = LocalContractRetriever(
            qdrant_host=settings.QDRANT_HOST,
            qdrant_port=settings.QDRANT_PORT,
            collection_name=settings.QDRANT_COLLECTION_NAME,
            model_name='all-MiniLM-L6-v2'  # Free local embeddings
        )

        self.approval_tool = ApprovalRequestTool(db_session)
        self.report_generator = ReportGeneratorTool()
        self.cache = CacheService()

    def review_contract(self,
                        contract_text: str,
                        contract_name: str,
                        contract_type: str,
                        focus_areas: Optional[List[str]] = None) -> Dict[str, Any]:

        cache_key = self._generate_cache_key(contract_text)

        cached_result = self.cache.get(cache_key)
        if cached_result:
            logger.info("Returning cached review result")
            return cached_result

        logger.info(f"Starting contract review for: {contract_name}")

        detected_clauses = self.clause_detector.detect_clauses(contract_text)
        logger.info(
            f"Phase 1 complete: Detected {len(detected_clauses.get('clauses', []))} clauses")

        risk_results = []
        clauses = detected_clauses.get('clauses', [])

        for clause in clauses:
            clause_text = clause.get('text', '')
            clause_type = clause.get('type', 'Other')

            if focus_areas and clause_type not in focus_areas:
                continue

            similar_clauses = self.retriever.retrieve_relevant_clauses(
                query=clause_text,
                top_k=5,
                clause_types=[clause_type]
            )

            risk_assessment = self.risk_reviewer.review_clause(
                clause_text=clause_text,
                clause_type=clause_type,
                similar_clauses=similar_clauses
            )

            risk_results.append({
                'clause': clause,
                'risk_assessment': risk_assessment,
                'similar_clauses': similar_clauses
            })

        logger.info(
            f"Phase 2 complete: Assessed {len(risk_results)} clauses for risk")

        aggregated_risks = self.risk_reviewer.aggregate_risks(
            [r['risk_assessment'] for r in risk_results]
        )

        recommendations = []
        for risk_result in risk_results:
            if risk_result['risk_assessment'].get('risk_level') in ['medium', 'high', 'critical']:
                rec = self.recommendation_agent.generate_recommendations(
                    clause_text=risk_result['clause'].get('text', ''),
                    risk_assessment=risk_result['risk_assessment']
                )
                recommendations.extend(rec.get('recommendations', []))

        logger.info(
            f"Phase 3 complete: Generated {len(recommendations)} recommendations")

        result = {
            'contract_name': contract_name,
            'contract_type': contract_type,
            'detected_clauses': detected_clauses,
            'risk_results': risk_results,
            'aggregated_risks': aggregated_risks,
            'recommendations': recommendations,
            'overall_risk_level': aggregated_risks.get('overall_risk_level', 'unknown')
        }

        self.cache.set(cache_key, result, ttl=3600)

        logger.info(
            f"Contract review complete. Overall risk: {result['overall_risk_level']}")

        return result

    def create_approval_request_if_needed(self,
                                          review_result: Dict[str, Any],
                                          requester: str = "AI Agent") -> Optional[Dict[str, Any]]:

        overall_risk = review_result.get('overall_risk_level', 'low')

        if overall_risk in ['high', 'critical']:
            logger.info(
                f"Creating approval request for {overall_risk} risk contract")

            approval_result = self.approval_tool.create_approval_request(
                contract_name=review_result['contract_name'],
                contract_type=review_result['contract_type'],
                risk_summary=review_result['aggregated_risks'],
                severity=overall_risk,
                requester=requester
            )

            return approval_result

        return None

    def generate_full_report(self, review_result: Dict[str, Any]) -> Dict[str, Any]:

        logger.info("Generating comprehensive review report")

        report_result = self.report_generator.generate_review_report(
            contract_name=review_result['contract_name'],
            contract_type=review_result['contract_type'],
            detected_clauses=review_result['detected_clauses'],
            risk_results=review_result['risk_results'],
            recommendations=review_result['recommendations'],
            overall_risk=review_result['overall_risk_level']
        )

        return report_result

    def _generate_cache_key(self, contract_text: str) -> str:
        text_hash = hashlib.md5(contract_text.encode()).hexdigest()
        return f"contract_review:{text_hash}"

    def query_clause_knowledge(self,
                               query: str,
                               clause_type: Optional[str] = None,
                               top_k: int = 10) -> List[Dict[str, Any]]:

        logger.info(f"Querying clause knowledge: {query}")

        clause_types = [clause_type] if clause_type else None

        results = self.retriever.retrieve_relevant_clauses(
            query=query,
            top_k=top_k,
            clause_types=clause_types
        )

        return results
