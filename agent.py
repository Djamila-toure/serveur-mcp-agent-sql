"""Agent client MCP : découvre les outils, en choisit un, l'appelle.

Avec LLM_API_KEY, le LLM choisit l'outil (function calling). Sinon, des règles simples (mode démo).
"""
import asyncio
import json
import os
import re
import sys

import httpx
from mcp import Client

from server import mcp


def choose_with_rules(question: str) -> tuple[str, dict] | None:
    number = re.search(r"\b\d{4}\b", question)
    if number:
        return "order_status", {"order_id": int(number.group())}
    if re.search(r"chiffre|revenu|ventes", question, re.I):
        return "revenue_by_client", {}
    return None


def choose_with_llm(question: str, tools) -> tuple[str, dict] | None:
    specs = [{"type": "function", "function": {"name": t.name, "description": t.description,
              "parameters": t.input_schema}} for t in tools]
    response = httpx.post(
        f"{os.getenv('LLM_BASE_URL', 'https://api.openai.com/v1')}/chat/completions",
        headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
        json={"model": os.getenv("LLM_MODEL", "gpt-4o-mini"), "tools": specs,
              "messages": [{"role": "user", "content": question}]},
        timeout=60,
    )
    response.raise_for_status()
    calls = response.json()["choices"][0]["message"].get("tool_calls")
    if not calls:
        return None
    return calls[0]["function"]["name"], json.loads(calls[0]["function"]["arguments"])


async def ask(question: str) -> dict:
    async with Client(mcp) as client:
        tools = (await client.list_tools()).tools
        if os.getenv("LLM_API_KEY"):
            choice = choose_with_llm(question, tools)
        else:
            choice = choose_with_rules(question)
        # Liste blanche : seuls les outils publiés par le serveur sont appelables
        if not choice or choice[0] not in {t.name for t in tools}:
            return {"tool": None, "result": "Je n'ai pas d'outil pour répondre à cette question."}
        result = await client.call_tool(*choice)
        return {"tool": choice[0], "result": result.content[0].text}


if __name__ == "__main__":
    print(asyncio.run(ask(" ".join(sys.argv[1:]) or "Où en est la commande 1003 ?")))
