import approvals

# Get the waiting claims
claims = approvals.waiting_claims()
if claims:
    claim = claims[0]
    print(f"Claim ID: {claim['claim_id']}")
    print(f"Employee: {claim['employee_name']} ({claim['employee_id']})")
    print(f"\nApprove link:")
    print(claim['links']['approve_link'])
    print(f"\nReject link:")
    print(claim['links']['reject_link'])
    
    # Save to file for testing
    with open("test_link.txt", "w") as f:
        f.write(claim['links']['approve_link'])
else:
    print("No claims waiting")
