from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import logging

from app.api.models import (
    ContractReviewRequest,
    ContractReviewResponse,
    ClauseQueryRequest,
    ClauseQueryResponse,
    ApprovalStatusUpdate,
    HealthResponse
)
from app.services.database import get_db
from app.services.orchestrator import ContractReviewOrchestrator
from app.mcp_tools.approval_request import ApprovalRequestTool

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/review", response_model=ContractReviewResponse)
async def review_contract(
    request: ContractReviewRequest,
    db: Session = Depends(get_db)
):
    try:
        orchestrator = ContractReviewOrchestrator(db)
        
        review_result = orchestrator.review_contract(
            contract_text=request.contract_text,
            contract_name=request.contract_name,
            contract_type=request.contract_type,
            focus_areas=request.focus_areas
        )
        
        approval_request = orchestrator.create_approval_request_if_needed(
            review_result=review_result
        )
        
        report_result = orchestrator.generate_full_report(review_result)
        
        response = ContractReviewResponse(
            contract_name=review_result['contract_name'],
            contract_type=review_result['contract_type'],
            overall_risk_level=review_result['overall_risk_level'],
            detected_clauses=review_result['detected_clauses'],
            aggregated_risks=review_result['aggregated_risks'],
            recommendations=review_result['recommendations'],
            approval_request=approval_request,
            report_generated=report_result
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error in contract review: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Contract review failed: {str(e)}"
        )

@router.post("/query-clauses", response_model=ClauseQueryResponse)
async def query_clauses(
    request: ClauseQueryRequest,
    db: Session = Depends(get_db)
):
    try:
        orchestrator = ContractReviewOrchestrator(db)
        
        results = orchestrator.query_clause_knowledge(
            query=request.query,
            clause_type=request.clause_type,
            top_k=request.top_k
        )
        
        return ClauseQueryResponse(
            query=request.query,
            results=results,
            total_results=len(results)
        )
        
    except Exception as e:
        logger.error(f"Error querying clauses: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Clause query failed: {str(e)}"
        )

@router.get("/approvals/pending")
async def get_pending_approvals(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    try:
        approval_tool = ApprovalRequestTool(db)
        pending = approval_tool.list_pending_approvals(limit=limit)
        
        return {
            "pending_approvals": pending,
            "count": len(pending)
        }
        
    except Exception as e:
        logger.error(f"Error fetching pending approvals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch approvals: {str(e)}"
        )

@router.get("/approvals/{request_id}")
async def get_approval_request(
    request_id: str,
    db: Session = Depends(get_db)
):
    try:
        approval_tool = ApprovalRequestTool(db)
        request = approval_tool.get_approval_request(request_id)
        
        if not request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Approval request not found"
            )
        
        return request
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching approval request: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch approval: {str(e)}"
        )

@router.put("/approvals/{request_id}")
async def update_approval_request(
    request_id: str,
    update: ApprovalStatusUpdate,
    db: Session = Depends(get_db)
):
    try:
        approval_tool = ApprovalRequestTool(db)
        
        result = approval_tool.update_approval_status(
            request_id=request_id,
            status=update.status,
            approved_by=update.approved_by,
            notes=update.notes
        )
        
        if not result.get('success'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result.get('error', 'Update failed')
            )
        
        return result
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating approval: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update approval: {str(e)}"
        )

@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        services={
            "api": "running",
            "database": "connected",
            "qdrant": "connected",
            "redis": "connected"
        }
    )
