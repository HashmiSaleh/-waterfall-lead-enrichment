import os
import argparse
import pandas as pd
import requests
from icp_scorer import score_lead

ENRICHMENT_API_KEY = os.getenv("ENRICHMENT_API_KEY", "demo_key")
HUBSPOT_API_KEY = os.getenv("HUBSPOT_API_KEY", "")

def provider_a_lookup(linkedin_url: str) -> dict:
    """Primary low-cost enrichment lookup (e.g., Apify / BlitzAPI / Apollo)."""
    # Replace with actual API endpoint call
    if "sarahjenkins" in linkedin_url:
        return {"email": "sarah@acmecloud.io", "phone": "+1-415-555-0192", "source": "Provider_A"}
    return {}

def provider_b_fallback(first_name: str, last_name: str, domain: str) -> dict:
    """Secondary fallback lookup only triggered if Provider A misses mobile/email."""
    # Replace with secondary provider endpoint (e.g., Lusha / ContactOut / Clay webhook)
    if domain == "buildflow.co":
        return {"email": f"{first_name.lower()}@{domain}", "phone": "+1-647-555-0148", "source": "Provider_B_Fallback"}
    return {"email": f"{first_name.lower()}@{domain}", "phone": None, "source": "Pattern_Match"}

def push_to_hubspot(lead_data: dict):
    """Pushes qualified leads (ICP Score >= 7) to HubSpot CRM."""
    if not HUBSPOT_API_KEY:
        print(f"  [Dry Run] Would sync {lead_data['email']} to HubSpot (Score: {lead_data['icp_score']})")
        return

    url = "https://hubapi.com"
    headers = {"Authorization": f"Bearer {HUBSPOT_API_KEY}", "Content-Type": "application/json"}
    payload = {
        "properties": {
            "email": lead_data["email"],
            "firstname": lead_data["first_name"],
            "lastname": lead_data["last_name"],
            "phone": lead_data.get("phone") or "",
            "company": lead_data["company"],
        }
    }
    requests.post(url, json=payload, headers=headers, timeout=10)

def run_pipeline(input_csv: str, output_csv: str):
    df = pd.read_csv(input_csv)
    enriched_rows = []

    for _, row in df.iterrows():
        print(f"Processing: {row['first_name']} {row['last_name']} ({row['company']})...")
        
        # Step 1: Waterfall Contact Enrichment
        contact = provider_a_lookup(row["linkedin_url"])
        if not contact.get("phone"):
            fallback = provider_b_fallback(row["first_name"], row["last_name"], row["domain"])
            contact = {**fallback, **{k: v for k, v in contact.items() if v}}

        # Step 2: AI ICP Qualification
        icp = score_lead(row["company"], row["title"], row["domain"])

        record = {
            **row.to_dict(),
            "email": contact.get("email"),
            "phone": contact.get("phone"),
            "enrichment_source": contact.get("source"),
            "icp_score": icp.get("score", 0),
            "icp_reason": icp.get("reason", ""),
        }
        enriched_rows.append(record)

        # Step 3: Route Qualified Leads to CRM
        if record["icp_score"] >= 7:
            push_to_hubspot(record)

    pd.DataFrame(enriched_rows).to_csv(output_csv, index=False)
    print(f"\nDone! Saved {len(enriched_rows)} enriched records to {output_csv}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Waterfall Lead Enrichment & AI ICP Scorer")
    parser.add_argument("--input", default="sample_leads.csv", help="Path to input CSV")
    parser.add_argument("--output", default="enriched_leads.csv", help="Path to output CSV")
    args = parser.parse_args()
    run_pipeline(args.input, args.output)

