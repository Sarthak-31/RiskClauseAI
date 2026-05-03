import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
import json

API_BASE_URL = "http://localhost:8000/api/v1"

SAMPLE_CONTRACT = """
VENDOR AGREEMENT

This Vendor Agreement ("Agreement") is entered into as of January 1, 2024, 
by and between TechCorp Inc. ("Company") and Software Solutions LLC ("Vendor").

1. TERM AND TERMINATION
This Agreement shall commence on the Effective Date and continue for an initial 
term of three (3) years. This Agreement shall automatically renew for successive 
one-year terms unless either party provides written notice of non-renewal at least 
thirty (30) days prior to the end of the then-current term.

2. PAYMENT TERMS
Vendor shall invoice Company monthly. Payment is due within fifteen (15) days of 
invoice date. Late payments shall accrue interest at 2% per month. Company shall 
pay a penalty of $500 for each day payment is late beyond the due date.

3. LIABILITY AND INDEMNIFICATION
Vendor shall indemnify, defend, and hold harmless Company from any and all claims, 
damages, losses, and expenses arising out of Vendor's performance under this Agreement, 
without limitation. Vendor's liability under this Agreement is unlimited and uncapped.

4. CONFIDENTIALITY
Vendor agrees to maintain the confidentiality of all Company information in perpetuity. 
This obligation survives termination of this Agreement indefinitely.

5. TERMINATION
Company may terminate this Agreement at any time, for any reason, with or without 
cause, upon written notice to Vendor. Vendor may not terminate this Agreement except 
in the event of Company's material breach that remains uncured for ninety (90) days.

6. GOVERNING LAW
This Agreement shall be governed by the laws of the State of Delaware, and Vendor 
hereby irrevocably consents to the exclusive jurisdiction of Delaware courts.
"""

def test_health():
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(json.dumps(response.json(), indent=2))

def test_contract_review():
    print("\n=== Testing Contract Review ===")
    
    payload = {
        "contract_text": SAMPLE_CONTRACT,
        "contract_name": "TechCorp Vendor Agreement",
        "contract_type": "Vendor Agreement",
        "focus_areas": ["Termination", "Liability/Indemnity", "Payment Terms"]
    }
    
    response = requests.post(
        f"{API_BASE_URL}/review",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nContract: {result['contract_name']}")
        print(f"Overall Risk Level: {result['overall_risk_level']}")
        print(f"\nDetected Clauses: {len(result['detected_clauses'].get('clauses', []))}")
        print(f"Recommendations: {len(result['recommendations'])}")
        
        if result.get('approval_request'):
            print(f"\nApproval Request Created: {result['approval_request']['request_id']}")
        
        if result.get('report_generated'):
            print(f"\nReport Generated: {result['report_generated']['filename']}")
        
        print("\n--- Sample Recommendations ---")
        for idx, rec in enumerate(result['recommendations'][:3], 1):
            print(f"\n{idx}. {rec.get('issue', 'N/A')}")
            print(f"   Priority: {rec.get('priority', 'N/A')}")
    else:
        print(f"Error: {response.text}")

def test_clause_query():
    print("\n=== Testing Clause Query ===")
    
    payload = {
        "query": "What are standard termination clauses in vendor agreements?",
        "clause_type": "Termination",
        "top_k": 5
    }
    
    response = requests.post(
        f"{API_BASE_URL}/query-clauses",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nQuery: {result['query']}")
        print(f"Results Found: {result['total_results']}")
        
        for idx, clause in enumerate(result['results'][:3], 1):
            print(f"\n{idx}. Score: {clause.get('score', 0):.3f}")
            print(f"   Type: {clause.get('clause_type', 'N/A')}")
            print(f"   Text: {clause.get('text', '')[:100]}...")
    else:
        print(f"Error: {response.text}")

def test_pending_approvals():
    print("\n=== Testing Pending Approvals ===")
    
    response = requests.get(f"{API_BASE_URL}/approvals/pending")
    
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"\nPending Approvals: {result['count']}")
        
        for approval in result['pending_approvals'][:5]:
            print(f"\n- {approval['contract_name']}")
            print(f"  Risk: {approval['risk_level']}")
            print(f"  ID: {approval['request_id']}")
    else:
        print(f"Error: {response.text}")

if __name__ == "__main__":
    print("=" * 60)
    print("AI Contract Risk Review Agent - System Test")
    print("=" * 60)
    
    try:
        test_health()
        test_contract_review()
        test_clause_query()
        test_pending_approvals()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\nError: Could not connect to API. Make sure the server is running.")
        print("Run: docker-compose -f docker/docker-compose.yml up")
    except Exception as e:
        print(f"\nError during testing: {str(e)}")
