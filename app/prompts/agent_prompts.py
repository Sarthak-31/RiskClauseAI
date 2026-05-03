CLAUSE_DETECTION_PROMPT = """You are a legal clause detection expert. Your task is to identify and extract important legal clauses from the provided contract text.

Focus on identifying:
- Termination clauses
- Indemnity and liability clauses
- Payment and pricing terms
- Confidentiality obligations
- Intellectual property rights
- Non-compete and exclusivity terms
- Warranty and representation clauses
- Dispute resolution mechanisms
- Governing law provisions
- Auto-renewal terms

For each clause you identify:
1. Extract the exact text
2. Classify the clause type
3. Summarize the key obligations
4. Note any parties involved

Contract Text:
{contract_text}

Provide your analysis in the following JSON format:
{{
  "clauses": [
    {{
      "type": "clause type",
      "text": "exact clause text",
      "summary": "brief summary of obligations",
      "parties": ["party names if applicable"]
    }}
  ]
}}
"""

RISK_REVIEW_PROMPT = """You are a legal risk assessment expert. Analyze the following clause for potential risks and red flags.

Consider these risk factors:
- Unlimited or uncapped liability
- One-sided indemnification
- Missing termination rights
- Aggressive payment penalties
- Automatic renewal without notice
- Broad confidentiality obligations
- Overly restrictive non-compete terms
- Unfavorable dispute resolution
- Lack of liability caps
- Ambiguous or vague language

Clause to Review:
{clause_text}

Clause Type: {clause_type}

Retrieved Similar Clauses (for comparison):
{similar_clauses}

Provide your risk assessment in the following JSON format:
{{
  "risk_level": "low/medium/high/critical",
  "risk_factors": [
    {{
      "factor": "specific risk identified",
      "severity": "low/medium/high",
      "explanation": "why this is risky"
    }}
  ],
  "comparison_notes": "how this compares to standard clauses",
  "overall_assessment": "summary of risks"
}}
"""

RECOMMENDATION_PROMPT = """You are a legal contract advisor. Based on the identified risks in the clause, provide recommendations for safer alternative wording.

Original Clause:
{clause_text}

Identified Risks:
{risk_assessment}

Provide your recommendations in the following JSON format:
{{
  "recommendations": [
    {{
      "issue": "specific issue to address",
      "suggested_change": "recommended modification",
      "rationale": "why this change improves the clause",
      "priority": "low/medium/high"
    }}
  ],
  "alternative_clause": "complete rewritten clause with safer terms",
  "key_improvements": ["list of key improvements made"]
}}
"""

CONTRACT_SUMMARY_PROMPT = """You are a legal contract reviewer. Create a comprehensive review summary for the analyzed contract.

Contract Title: {contract_title}
Contract Type: {contract_type}

Detected Clauses:
{detected_clauses}

Risk Assessment Results:
{risk_results}

Recommendations:
{recommendations}

Create a professional legal review summary that includes:
1. Executive Summary
2. Key Findings
3. Risk Analysis by Category
4. Critical Issues Requiring Attention
5. Recommended Actions
6. Overall Risk Rating

Format the output as a structured report suitable for legal and procurement teams.
"""
