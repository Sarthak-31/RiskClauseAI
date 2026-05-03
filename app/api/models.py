from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ContractReviewRequest(BaseModel):
    contract_text: str = Field(..., description="Full text of the contract to review")
    contract_name: str = Field(..., description="Name/title of the contract")
    contract_type: str = Field(default="General Commercial Agreement", description="Type of contract")
    focus_areas: Optional[List[str]] = Field(default=None, description="Specific clause types to focus on")

class ClauseQueryRequest(BaseModel):
    query: str = Field(..., description="Natural language query about clauses")
    clause_type: Optional[str] = Field(default=None, description="Filter by clause type")
    top_k: int = Field(default=10, description="Number of results to return")

class ApprovalStatusUpdate(BaseModel):
    status: str = Field(..., description="New status: approved, rejected, under_review")
    approved_by: str = Field(..., description="Name of approver")
    notes: Optional[str] = Field(default=None, description="Approval notes")

class ClauseResult(BaseModel):
    type: str
    text: str
    summary: str
    parties: List[str] = []

class RiskFactor(BaseModel):
    factor: str
    severity: str
    explanation: str

class RiskAssessment(BaseModel):
    risk_level: str
    risk_factors: List[RiskFactor]
    comparison_notes: str
    overall_assessment: str

class Recommendation(BaseModel):
    issue: str
    suggested_change: str
    rationale: str
    priority: str

class ContractReviewResponse(BaseModel):
    contract_name: str
    contract_type: str
    overall_risk_level: str
    detected_clauses: Dict[str, Any]
    aggregated_risks: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    approval_request: Optional[Dict[str, Any]] = None
    report_generated: Optional[Dict[str, Any]] = None

class ClauseQueryResponse(BaseModel):
    query: str
    results: List[Dict[str, Any]]
    total_results: int

class HealthResponse(BaseModel):
    status: str
    timestamp: datetime
    services: Dict[str, str]
