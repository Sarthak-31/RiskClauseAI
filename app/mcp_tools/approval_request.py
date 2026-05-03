from typing import Dict, Any, Optional, List
from datetime import datetime
import uuid
import logging
from sqlalchemy.orm import Session
from app.services.database import ApprovalRequest, ApprovalStatus

logger = logging.getLogger(__name__)

class ApprovalRequestTool:
    
    def __init__(self, db_session: Session):
        self.db = db_session
    
    def create_approval_request(self,
                               contract_name: str,
                               contract_type: str,
                               risk_summary: Dict[str, Any],
                               severity: str,
                               requester: str = "AI Contract Agent",
                               additional_notes: Optional[str] = None) -> Dict[str, Any]:
        
        request_id = str(uuid.uuid4())
        
        approval_request = ApprovalRequest(
            request_id=request_id,
            contract_name=contract_name,
            contract_type=contract_type,
            risk_level=severity,
            risk_summary=str(risk_summary),
            requester=requester,
            status=ApprovalStatus.PENDING,
            additional_notes=additional_notes,
            created_at=datetime.utcnow()
        )
        
        try:
            self.db.add(approval_request)
            self.db.commit()
            self.db.refresh(approval_request)
            
            logger.info(f"Created approval request: {request_id}")
            
            return {
                'success': True,
                'request_id': request_id,
                'status': 'pending',
                'message': f'Approval request created for {contract_name}',
                'escalation_required': severity in ['high', 'critical'],
                'created_at': approval_request.created_at.isoformat()
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating approval request: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_approval_request(self, request_id: str) -> Optional[Dict[str, Any]]:
        
        try:
            request = self.db.query(ApprovalRequest).filter(
                ApprovalRequest.request_id == request_id
            ).first()
            
            if not request:
                return None
            
            return {
                'request_id': request.request_id,
                'contract_name': request.contract_name,
                'contract_type': request.contract_type,
                'risk_level': request.risk_level,
                'status': request.status.value,
                'requester': request.requester,
                'created_at': request.created_at.isoformat(),
                'updated_at': request.updated_at.isoformat() if request.updated_at else None,
                'approved_by': request.approved_by,
                'approval_notes': request.approval_notes
            }
            
        except Exception as e:
            logger.error(f"Error retrieving approval request: {str(e)}")
            return None
    
    def update_approval_status(self,
                              request_id: str,
                              status: str,
                              approved_by: str,
                              notes: Optional[str] = None) -> Dict[str, Any]:
        
        try:
            request = self.db.query(ApprovalRequest).filter(
                ApprovalRequest.request_id == request_id
            ).first()
            
            if not request:
                return {
                    'success': False,
                    'error': 'Approval request not found'
                }
            
            request.status = ApprovalStatus[status.upper()]
            request.approved_by = approved_by
            request.approval_notes = notes
            request.updated_at = datetime.utcnow()
            
            self.db.commit()
            
            logger.info(f"Updated approval request {request_id} to {status}")
            
            return {
                'success': True,
                'request_id': request_id,
                'status': status,
                'updated_at': request.updated_at.isoformat()
            }
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating approval status: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_pending_approvals(self, limit: int = 50) -> List[Dict[str, Any]]:
        
        try:
            requests = self.db.query(ApprovalRequest).filter(
                ApprovalRequest.status == ApprovalStatus.PENDING
            ).order_by(
                ApprovalRequest.created_at.desc()
            ).limit(limit).all()
            
            return [
                {
                    'request_id': req.request_id,
                    'contract_name': req.contract_name,
                    'risk_level': req.risk_level,
                    'created_at': req.created_at.isoformat()
                }
                for req in requests
            ]
            
        except Exception as e:
            logger.error(f"Error listing pending approvals: {str(e)}")
            return []
    
    def generate_escalation_email(self,
                                  request_id: str,
                                  recipient: str = "legal@company.com") -> Dict[str, Any]:
        
        request = self.get_approval_request(request_id)
        
        if not request:
            return {
                'success': False,
                'error': 'Request not found'
            }
        
        email_body = f"""
Subject: URGENT: Contract Review Approval Required - {request['contract_name']}

Dear Legal Team,

An AI-powered contract review has identified {request['risk_level'].upper()} risk issues 
in the following contract that require immediate attention:

Contract Name: {request['contract_name']}
Contract Type: {request['contract_type']}
Risk Level: {request['risk_level'].upper()}
Request ID: {request_id}

Please review the detailed risk assessment and provide approval or request modifications.

Access the full review at: [Review Dashboard URL]

This is an automated notification from the AI Contract Risk Review System.
        """
        
        return {
            'success': True,
            'recipient': recipient,
            'subject': f"URGENT: Contract Review Approval Required - {request['contract_name']}",
            'body': email_body.strip(),
            'priority': 'high' if request['risk_level'] in ['high', 'critical'] else 'normal'
        }
