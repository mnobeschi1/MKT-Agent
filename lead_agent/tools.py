"""Tool definitions and implementations for the lead generation agent."""

import json
from datetime import datetime
from pathlib import Path

from .models import Lead, SearchCriteria

# ── Tool schemas (passed to Claude) ──────────────────────────────────────────

TOOL_SEARCH_PROSPECTS = {
    "name": "search_prospects",
    "description": (
        "Search for potential leads that match the target criteria. "
        "Returns a list of prospect profiles with name, title, company, and contact hints. "
        "Use this first to find candidates before qualifying them."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "industry": {"type": "string", "description": "Target industry"},
            "company_size": {"type": "string", "description": "Company size range, e.g. '10-50 employees'"},
            "target_role": {"type": "string", "description": "Job title or role to target"},
            "geography": {"type": "string", "description": "Geographic region or country"},
            "keywords": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Additional keywords to refine the search",
            },
            "count": {
                "type": "integer",
                "description": "Number of prospects to return (1-20)",
                "default": 5,
            },
        },
        "required": ["industry", "target_role"],
    },
}

TOOL_QUALIFY_LEAD = {
    "name": "qualify_lead",
    "description": (
        "Qualify a prospect against the ideal customer profile. "
        "Scores the lead 0-100 and explains whether they are worth pursuing."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "prospect_name": {"type": "string"},
            "prospect_title": {"type": "string"},
            "prospect_company": {"type": "string"},
            "prospect_industry": {"type": "string"},
            "company_size": {"type": "string"},
            "location": {"type": "string"},
            "ideal_customer_profile": {
                "type": "string",
                "description": "Description of the ideal customer to score against",
            },
        },
        "required": [
            "prospect_name",
            "prospect_title",
            "prospect_company",
            "ideal_customer_profile",
        ],
    },
}

TOOL_DRAFT_OUTREACH = {
    "name": "draft_outreach",
    "description": (
        "Write a personalized cold-outreach email for a qualified lead. "
        "Returns a subject line and email body tailored to the prospect's role and company."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "prospect_name": {"type": "string"},
            "prospect_title": {"type": "string"},
            "prospect_company": {"type": "string"},
            "product_description": {
                "type": "string",
                "description": "What we sell and the value it delivers",
            },
            "pain_points": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Known pain points relevant to this prospect",
            },
            "tone": {
                "type": "string",
                "enum": ["professional", "casual", "direct"],
                "default": "professional",
            },
        },
        "required": [
            "prospect_name",
            "prospect_title",
            "prospect_company",
            "product_description",
        ],
    },
}

TOOL_SAVE_LEADS = {
    "name": "save_leads",
    "description": "Persist the final list of qualified leads with their outreach messages to a JSON file.",
    "input_schema": {
        "type": "object",
        "properties": {
            "leads": {
                "type": "array",
                "items": {
                    "type": "object",
                    "description": "Lead object with all fields populated",
                },
            },
            "campaign_name": {
                "type": "string",
                "description": "Name of this lead-gen campaign",
            },
        },
        "required": ["leads", "campaign_name"],
    },
}

ALL_TOOLS = [
    TOOL_SEARCH_PROSPECTS,
    TOOL_QUALIFY_LEAD,
    TOOL_DRAFT_OUTREACH,
    TOOL_SAVE_LEADS,
]


# ── Tool implementations ──────────────────────────────────────────────────────

def execute_search_prospects(args: dict) -> str:
    """
    Simulated prospect database. In production, integrate with LinkedIn Sales
    Navigator, Apollo.io, Clearbit, or similar APIs.
    """
    industry = args.get("industry", "")
    role = args.get("target_role", "")
    company_size = args.get("company_size", "")
    geography = args.get("geography", "United States")
    count = min(int(args.get("count", 5)), 20)

    # Simulated prospects — replace with real API calls
    prospect_pool = [
        {
            "name": "Sarah Chen",
            "title": "VP of Marketing",
            "company": "TechFlow Solutions",
            "industry": industry or "SaaS",
            "company_size": company_size or "51-200 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/sarahchen-example",
            "email_guess": "s.chen@techflowsolutions.com",
        },
        {
            "name": "Marcus Rivera",
            "title": role or "Head of Growth",
            "company": "Nexus Data Inc.",
            "industry": industry or "Analytics",
            "company_size": company_size or "10-50 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/marcusrivera-example",
            "email_guess": "marcus@nexusdata.io",
        },
        {
            "name": "Priya Nair",
            "title": role or "Director of Operations",
            "company": "CloudBridge Corp",
            "industry": industry or "Cloud Services",
            "company_size": company_size or "201-1000 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/priyanair-example",
            "email_guess": "p.nair@cloudbridgecorp.com",
        },
        {
            "name": "James O'Brien",
            "title": role or "CTO",
            "company": "StartupLaunch AI",
            "industry": industry or "AI / ML",
            "company_size": "10-50 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/jamesobrien-example",
            "email_guess": "james@startuplaunch.ai",
        },
        {
            "name": "Aisha Johnson",
            "title": role or "VP of Sales",
            "company": "ScaleUp Ventures",
            "industry": industry or "E-commerce",
            "company_size": company_size or "51-200 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/aishajohnson-example",
            "email_guess": "a.johnson@scaleupventures.com",
        },
        {
            "name": "Liu Wei",
            "title": role or "Head of Product",
            "company": "Quantum Platforms",
            "industry": industry or "FinTech",
            "company_size": "201-1000 employees",
            "location": geography,
            "linkedin_url": "https://linkedin.com/in/liuwei-example",
            "email_guess": "liu.wei@quantumplatforms.com",
        },
    ]

    results = prospect_pool[:count]
    return json.dumps(
        {"found": len(results), "prospects": results},
        indent=2,
    )


def execute_qualify_lead(args: dict) -> str:
    """
    Scores a lead against the ideal customer profile.
    In production, enrich with firmographic data from Clearbit / ZoomInfo.
    """
    name = args.get("prospect_name", "")
    title = args.get("prospect_title", "").lower()
    company = args.get("prospect_company", "")
    icp = args.get("ideal_customer_profile", "").lower()
    company_size = args.get("company_size", "")

    score = 50  # baseline

    # Simple heuristic scoring
    senior_titles = ["vp", "director", "head of", "cto", "cmo", "ceo", "chief"]
    if any(t in title for t in senior_titles):
        score += 20

    size_match_keywords = ["50", "100", "200", "startup", "mid"]
    if any(k in company_size.lower() for k in size_match_keywords):
        score += 15

    icp_keywords = icp.split()
    title_words = title.split()
    overlap = sum(1 for w in title_words if w in icp_keywords)
    score += min(overlap * 5, 15)

    score = max(0, min(score, 100))
    qualified = score >= 60

    reason = (
        f"Score {score}/100. "
        + ("Strong match — senior decision-maker at appropriately-sized company. "
           if qualified
           else "Weak match — may not be the right level or company fit. ")
        + f"Title '{args.get('prospect_title')}' evaluated against ICP criteria."
    )

    return json.dumps(
        {
            "prospect": name,
            "company": company,
            "score": score,
            "qualified": qualified,
            "reason": reason,
        }
    )


def execute_draft_outreach(args: dict) -> str:
    """
    Generates an outreach template. The main Claude loop fills in
    the personalized content; this just structures the call.
    """
    name = args.get("prospect_name", "")
    first_name = name.split()[0] if name else "there"
    title = args.get("prospect_title", "")
    company = args.get("prospect_company", "")
    product = args.get("product_description", "our solution")
    pain_points = args.get("pain_points", [])
    tone = args.get("tone", "professional")

    pain_line = (
        f"I noticed that {pain_points[0].lower()}"
        if pain_points
        else "I came across your work"
    )

    if tone == "casual":
        subject = f"Quick thought for {company}"
        greeting = f"Hey {first_name},"
    elif tone == "direct":
        subject = f"ROI opportunity for {company}'s {title.split()[-1]} team"
        greeting = f"Hi {first_name},"
    else:
        subject = f"Idea for {company} — {title}"
        greeting = f"Hi {first_name},"

    body = (
        f"{greeting}\n\n"
        f"{pain_line} and thought {product} could be relevant for {company}.\n\n"
        f"Would you be open to a 15-minute call to explore whether it's a fit?\n\n"
        f"Best,\n[Your Name]"
    )

    return json.dumps({"subject": subject, "body": body})


def execute_save_leads(args: dict, output_dir: Path = Path("output")) -> str:
    """Saves qualified leads to a timestamped JSON file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    campaign = args.get("campaign_name", "campaign")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = output_dir / f"{campaign.replace(' ', '_')}_{timestamp}.json"

    leads = args.get("leads", [])
    payload = {
        "campaign": campaign,
        "generated_at": datetime.now().isoformat(),
        "total_leads": len(leads),
        "leads": leads,
    }

    filename.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    return json.dumps({"saved": True, "file": str(filename), "count": len(leads)})


# ── Dispatcher ────────────────────────────────────────────────────────────────

def dispatch_tool(tool_name: str, tool_input: dict) -> str:
    """Route a tool call to the appropriate implementation."""
    handlers = {
        "search_prospects": execute_search_prospects,
        "qualify_lead": execute_qualify_lead,
        "draft_outreach": execute_draft_outreach,
        "save_leads": execute_save_leads,
    }
    handler = handlers.get(tool_name)
    if handler is None:
        return json.dumps({"error": f"Unknown tool: {tool_name}"})
    return handler(tool_input)
