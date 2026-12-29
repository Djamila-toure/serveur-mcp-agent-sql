"""Serveur MCP exposant une base de commandes fictive, en lecture seule."""
import sqlite3

from mcp.server import MCPServer

mcp = MCPServer("commandes")


def database() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:", check_same_thread=False)
    db.execute("CREATE TABLE orders(id INTEGER PRIMARY KEY, client TEXT, status TEXT, amount REAL)")
    db.executemany(
        "INSERT INTO orders VALUES (?,?,?,?)",
        [(1001, "Alpha", "livrée", 250.0), (1002, "Beta", "en préparation", 90.5),
         (1003, "Alpha", "expédiée", 410.0), (1004, "Gamma", "annulée", 35.0)],
    )
    db.execute("PRAGMA query_only = ON")  # aucune écriture possible
    return db


DB = database()


@mcp.tool()
def order_status(order_id: int) -> dict:
    """Donne le statut et le montant d'une commande."""
    row = DB.execute("SELECT client, status, amount FROM orders WHERE id = ?", (order_id,)).fetchone()
    if not row:
        return {"error": "commande introuvable"}
    return {"order_id": order_id, "client": row[0], "status": row[1], "amount": row[2]}


@mcp.tool()
def revenue_by_client() -> dict:
    """Chiffre d'affaires par client, hors commandes annulées."""
    rows = DB.execute("SELECT client, SUM(amount) FROM orders WHERE status != 'annulée' GROUP BY client")
    return dict(rows.fetchall())


if __name__ == "__main__":
    mcp.run()  # transport stdio
