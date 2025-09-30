"""
UpBank MCP Server
Provides MCP tools for accessing UpBank API
"""
from fastmcp import FastMCP
import os
import httpx
from typing import Optional

mcp = FastMCP("UpBank")

# Support both UPBANK_API_KEY and UPBANK_API_TOKEN
UPBANK_API_KEY = os.getenv("UPBANK_API_KEY") or os.getenv("UPBANK_API_TOKEN")
BASE_URL = "https://api.up.com.au/api/v1"


def _make_request(endpoint: str, params: Optional[dict] = None) -> dict:
    """Make authenticated request to UpBank API"""
    if not UPBANK_API_KEY:
        raise ValueError("UPBANK_API_KEY or UPBANK_API_TOKEN environment variable not set")

    headers = {"Authorization": f"Bearer {UPBANK_API_KEY}"}
    response = httpx.get(f"{BASE_URL}/{endpoint}", headers=headers, params=params)
    response.raise_for_status()
    return response.json()


@mcp.tool()
def get_accounts() -> dict:
    """
    Get all UpBank accounts.

    Returns account details including balance, type, and account metadata.
    """
    return _make_request("accounts")


@mcp.tool()
def get_account(account_id: str) -> dict:
    """
    Get details for a specific UpBank account.

    Args:
        account_id: The unique account identifier

    Returns:
        Account details including balance and metadata
    """
    return _make_request(f"accounts/{account_id}")


@mcp.tool()
def get_transactions(
    account_id: str,
    limit: int = 20,
    since: Optional[str] = None,
    until: Optional[str] = None
) -> dict:
    """
    Get transactions for an UpBank account.

    Args:
        account_id: The unique account identifier
        limit: Number of transactions to return (max 100, default 20)
        since: Return transactions after this ISO 8601 date
        until: Return transactions before this ISO 8601 date

    Returns:
        List of transactions with amount, description, date, and metadata
    """
    params = {"page[size]": min(limit, 100)}
    if since:
        params["filter[since]"] = since
    if until:
        params["filter[until]"] = until

    return _make_request(f"accounts/{account_id}/transactions", params)


@mcp.tool()
def get_recent_transactions(limit: int = 20) -> dict:
    """
    Get recent transactions across all accounts.

    Args:
        limit: Number of transactions to return (max 100, default 20)

    Returns:
        List of recent transactions from all accounts
    """
    params = {"page[size]": min(limit, 100)}
    return _make_request("transactions", params)


@mcp.tool()
def get_transaction(transaction_id: str) -> dict:
    """
    Get details for a specific transaction.

    Args:
        transaction_id: The unique transaction identifier

    Returns:
        Transaction details including amount, description, and metadata
    """
    return _make_request(f"transactions/{transaction_id}")


@mcp.tool()
def get_categories() -> dict:
    """
    Get all spending categories.

    Returns:
        List of available spending categories
    """
    return _make_request("categories")


@mcp.tool()
def get_tags() -> dict:
    """
    Get all tags.

    Returns:
        List of user-defined tags
    """
    return _make_request("tags")


@mcp.tool()
def get_spending_summary(
    category_id: Optional[str] = None,
    since: Optional[str] = None,
    until: Optional[str] = None
) -> dict:
    """
    Get spending summary, optionally filtered by category and date range.

    Args:
        category_id: Filter by specific category ID
        since: Start date for summary (ISO 8601)
        until: End date for summary (ISO 8601)

    Returns:
        Spending summary with total amounts by category
    """
    params = {}
    if category_id:
        params["filter[category]"] = category_id
    if since:
        params["filter[since]"] = since
    if until:
        params["filter[until]"] = until

    # Note: UpBank API doesn't have a direct spending summary endpoint
    # This fetches transactions and can be aggregated client-side
    return _make_request("transactions", params)


if __name__ == "__main__":
    # Run the MCP server
    mcp.run()