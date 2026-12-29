import asyncio
import sqlite3

import pytest

from agent import ask
from server import DB


@pytest.fixture(autouse=True)
def demo_mode(monkeypatch):
    monkeypatch.delenv("LLM_API_KEY", raising=False)


def test_order_status():
    answer = asyncio.run(ask("Statut de la commande 1003 ?"))
    assert answer["tool"] == "order_status" and "expédiée" in answer["result"]


def test_revenue():
    answer = asyncio.run(ask("Quel est le chiffre d'affaires par client ?"))
    assert "660" in answer["result"]


def test_out_of_scope():
    assert asyncio.run(ask("Raconte une blague"))["tool"] is None


def test_database_is_read_only():
    with pytest.raises(sqlite3.OperationalError):
        DB.execute("DELETE FROM orders")
