import os
import sys

import anyio
from dotenv import load_dotenv

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    TextBlock,
    query,
)

load_dotenv()


MCP_SERVERS = {
    "shopify": {
        "command": "npx",
        "args": ["-y", "@shopify/dev-mcp@latest"],
        "env": {
            "SHOPIFY_ACCESS_TOKEN": os.environ.get("SHOPIFY_ACCESS_TOKEN", ""),
            "SHOPIFY_STORE_DOMAIN": os.environ.get("SHOPIFY_STORE_DOMAIN", ""),
        },
    },
    "quickbooks": {
        "command": "npx",
        "args": ["-y", "@intuit/mcp-server-quickbooks@latest"],
        "env": {
            "QUICKBOOKS_CLIENT_ID": os.environ.get("QUICKBOOKS_CLIENT_ID", ""),
            "QUICKBOOKS_CLIENT_SECRET": os.environ.get("QUICKBOOKS_CLIENT_SECRET", ""),
            "QUICKBOOKS_REFRESH_TOKEN": os.environ.get("QUICKBOOKS_REFRESH_TOKEN", ""),
            "QUICKBOOKS_REALM_ID": os.environ.get("QUICKBOOKS_REALM_ID", ""),
        },
    },
    "gdrive": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-gdrive"],
        "env": {
            "GDRIVE_CREDENTIALS_PATH": os.environ.get("GDRIVE_CREDENTIALS_PATH", ""),
        },
    },
}


SYSTEM_PROMPT = """You are a multi-service data agent.

You have read access to three systems via MCP tools:
- Shopify (orders, products, customers, inventory)
- QuickBooks (invoices, expenses, accounts, reports)
- Google Drive (docs, sheets, files)

When the user asks for data:
1. Decide which service(s) to query.
2. Call the relevant MCP tools.
3. Return a concise, structured answer and cite which service each fact came from.
Never invent data. If a tool fails or a service is unavailable, say so."""


async def run(prompt: str) -> None:
    options = ClaudeAgentOptions(
        mcp_servers=MCP_SERVERS,
        system_prompt=SYSTEM_PROMPT,
        permission_mode="acceptEdits",
    )

    async for msg in query(prompt=prompt, options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, TextBlock):
                    print(block.text)


def main() -> None:
    prompt = " ".join(sys.argv[1:]).strip()
    if not prompt:
        prompt = input("Ask: ").strip()
    if not prompt:
        sys.exit("no prompt given")
    anyio.run(run, prompt)


if __name__ == "__main__":
    main()
