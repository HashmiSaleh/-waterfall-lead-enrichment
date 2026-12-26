# Waterfall Lead Enrichment & ICP Scorer ⚡

A lightweight, cost-optimized waterfall enrichment script that takes a CSV of prospects, queries multiple data providers sequentially (stopping as soon as a verified mobile number or email is found), scores ICP fit via LLM, and pushes qualified leads directly to HubSpot.

### 💡 Why I Built This
Single-provider data tools leave 30–40% of B2B contact records incomplete, while enterprise enrichment platforms charge $1,000+/month. This pipeline replicates enterprise waterfall logic using modular API calls and LLM qualification at a fraction of the cost.

### 🔄 How It Works
1. **Ingest:** Reads raw company/contact rows from `sample_leads.csv`.
2. **Waterfall Lookup:** Queries Provider A $\rightarrow$ falls back to Provider B only if mobile/email is missing.
3. **AI ICP Qualification:** Uses an LLM prompt (`icp_scorer.py`) to analyze company context and assign a `1–10` fit score.
4. **CRM Sync:** Pushes records scoring `7+` into HubSpot via REST API.

### 🚀 Quickstart
```bash
git clone https://github.com
cd waterfall-lead-enrichment
pip install requests pandas openai
export ENRICHMENT_API_KEY="your_key"
export LLM_API_KEY="your_key"
python enrich.py --input sample_leads.csv
```
