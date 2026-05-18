"""Core lead generation agent using Claude with tool use and prompt caching."""

import json
from typing import Iterator

import anthropic

from .models import SearchCriteria
from .tools import ALL_TOOLS, dispatch_tool

MODEL = "claude-opus-4-7"

SYSTEM_PROMPT = """You are an expert B2B lead generation specialist. Your job is to:

1. **Search** for prospects that match the target criteria using the search_prospects tool.
2. **Qualify** each prospect against the ideal customer profile using the qualify_lead tool.
   Only keep prospects with a score of 60 or higher.
3. **Draft** personalized outreach emails for all qualified leads using the draft_outreach tool.
4. **Save** the final list of qualified leads with their outreach messages using the save_leads tool.

Guidelines:
- Always search before qualifying. Never invent prospect data.
- Qualify every prospect you find — do not skip any.
- Draft outreach only for qualified leads (score ≥ 60).
- Be concise and specific in outreach emails. No generic filler.
- After saving, provide a brief summary: total found, total qualified, file location.

Work methodically through each step. Use all four tools in sequence."""


def _build_ideal_customer_profile(criteria: SearchCriteria) -> str:
    parts = [
        f"Industry: {criteria.industry}",
        f"Company size: {criteria.company_size}",
        f"Target role: {criteria.target_role}",
        f"Geography: {criteria.geography}",
    ]
    if criteria.pain_points:
        parts.append(f"Pain points: {', '.join(criteria.pain_points)}")
    return ". ".join(parts)


def run_agent(criteria: SearchCriteria, campaign_name: str) -> Iterator[str]:
    """
    Run the lead generation agent. Yields status strings as the agent works.
    Returns when the agent has completed all steps and saved the leads file.
    """
    client = anthropic.Anthropic()
    icp = _build_ideal_customer_profile(criteria)

    user_message = (
        f"Run a lead generation campaign called '{campaign_name}'.\n\n"
        f"**Target Criteria:**\n"
        f"- Industry: {criteria.industry}\n"
        f"- Company size: {criteria.company_size}\n"
        f"- Target role: {criteria.target_role}\n"
        f"- Geography: {criteria.geography}\n"
        f"- Pain points: {', '.join(criteria.pain_points) or 'not specified'}\n\n"
        f"**Our product:** {criteria.product_description or 'Not specified'}\n\n"
        f"**Ideal customer profile:** {icp}\n\n"
        f"Search for 6 prospects, qualify all of them, draft outreach for qualified ones, "
        f"then save the results."
    )

    messages: list[dict] = [{"role": "user", "content": user_message}]

    yield "🚀 Starting lead generation agent...\n"

    # Agentic tool-use loop
    while True:
        response = client.messages.create(
            model=MODEL,
            max_tokens=8192,
            thinking={"type": "adaptive"},
            # Cache the system prompt — stable across all campaign runs
            system=[
                {
                    "type": "text",
                    "text": SYSTEM_PROMPT,
                    "cache_control": {"type": "ephemeral"},
                }
            ],
            tools=ALL_TOOLS,  # type: ignore[arg-type]
            messages=messages,
        )

        # Append assistant response to history
        messages.append({"role": "assistant", "content": response.content})

        # Stream text blocks to the caller
        for block in response.content:
            if block.type == "text" and block.text.strip():
                yield block.text + "\n"

        if response.stop_reason == "end_turn":
            break

        if response.stop_reason != "tool_use":
            yield f"⚠️  Unexpected stop reason: {response.stop_reason}\n"
            break

        # Execute all tool calls
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            yield f"\n🔧 Tool: **{block.name}**\n"

            result_str = dispatch_tool(block.name, block.input)  # type: ignore[arg-type]

            # Pretty-print tool output for transparency
            try:
                result_data = json.loads(result_str)
                yield f"   Result: {json.dumps(result_data, indent=2)[:500]}\n"
            except json.JSONDecodeError:
                yield f"   Result: {result_str[:200]}\n"

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                }
            )

        messages.append({"role": "user", "content": tool_results})

    yield "\n✅ Lead generation complete.\n"
