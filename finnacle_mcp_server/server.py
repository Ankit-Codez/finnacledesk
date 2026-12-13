"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


def _load_expense_claims(employee_id: str) -> list[dict]:
    """Load and return all expense claims for the given employee, newest first.
    
    Reads data/expense_claims.csv, filters to the employee, sorts by submitted_on
    descending, and converts amounts to numbers.
    """
    import csv
    from pathlib import Path
    
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    claims = []
    
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["employee_id"] == employee_id:
                # Convert amount to number
                row["amount"] = int(row["amount"])
                claims.append(row)
    
    # Sort by submitted_on descending (newest first)
    claims.sort(key=lambda c: c["submitted_on"], reverse=True)
    
    return claims


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.
    
    Takes no input. Returns a JSON list of the asker's expense claims, newest first
    (sorted by submitted_on date descending). Each claim has these fields:
    
    - claim_id: string, the claim's unique ID (e.g., "EXP-0033")
    - employee_id: string, the employee who made the claim (e.g., "E017")
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, who was paid (e.g., "The Bay Leaf")
    - category: string, expense type (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: number in rupees (e.g., 4200)
    - status: string, "pending" or "approved"
    - decided_by: string, who approved it, or empty if pending
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted
    
    Returns an empty list if the employee has no claims.
    """
    asker_id = asker_id_from(ctx)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    claims = _load_expense_claims(asker_id)
    return json.dumps(claims, ensure_ascii=False)
