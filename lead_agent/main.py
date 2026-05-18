"""CLI entry point for the lead generation agent."""

import os
import sys

from dotenv import load_dotenv

from .agent import run_agent
from .models import SearchCriteria


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default


def prompt_list(label: str) -> list[str]:
    raw = input(f"{label} (comma-separated, or leave blank): ").strip()
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def main() -> None:
    load_dotenv()

    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Error: ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")
        sys.exit(1)

    print("\n" + "=" * 60)
    print("  B2B Lead Generation Agent")
    print("=" * 60 + "\n")

    print("Define your target audience:\n")

    criteria = SearchCriteria(
        industry=prompt("Industry", "SaaS / Software"),
        company_size=prompt("Company size", "51-200 employees"),
        target_role=prompt("Target role", "VP of Marketing"),
        geography=prompt("Geography", "United States"),
        pain_points=prompt_list("Pain points (e.g. low MQL conversion, high CAC)"),
        product_description=prompt(
            "Your product description",
            "An AI-powered sales enablement platform that cuts deal cycles by 30%",
        ),
    )

    campaign_name = prompt("\nCampaign name", "Q3 Outbound")

    print("\n" + "-" * 60 + "\n")

    for update in run_agent(criteria, campaign_name):
        print(update, end="", flush=True)

    print("\n" + "=" * 60 + "\n")


if __name__ == "__main__":
    main()
