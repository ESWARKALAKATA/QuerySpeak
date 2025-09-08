import sqlite3
import csv
import re
from pathlib import Path
from typing import Optional, List, Dict
from src.common.settings import settings

_CONN: Optional[sqlite3.Connection] = None

def get_connection() -> sqlite3.Connection:
    global _CONN
    if _CONN is None:
        settings.data_dir.mkdir(parents=True, exist_ok=True)
        _CONN = sqlite3.connect(settings.sqlite_path, check_same_thread=False)
        _CONN.row_factory = sqlite3.Row
    return _CONN

def _sanitize_column_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", name.strip())
    if not cleaned:
        cleaned = "col"
    if cleaned[0].isdigit():
        cleaned = f"c_{cleaned}"
    return cleaned

def _create_salesdata(cur: sqlite3.Cursor):
    cur.execute("""
    CREATE TABLE IF NOT EXISTS SalesData (
        RegionName TEXT,
        CountryName TEXT,
        State TEXT,
        City TEXT,
        PostalCode TEXT,
        WarehouseAddress TEXT,
        WarehouseName TEXT,
        EmployeeName TEXT,
        EmployeeEmail TEXT,
        EmployeePhone TEXT,
        EmployeeHireDate TEXT,
        EmployeeJobTitle TEXT,
        CategoryName TEXT,
        ProductName TEXT,
        ProductDescription TEXT,
        ProductStandardCost REAL,
        Profit REAL,
        ProductListPrice REAL,
        CustomerName TEXT,
        CustomerAddress TEXT,
        CustomerCreditLimit INTEGER,
        CustomerEmail TEXT,
        CustomerPhone TEXT,
        Status TEXT,
        OrderDate TEXT,
        OrderItemQuantity INTEGER,
        PerUnitPrice REAL,
        TotalItemQuantity INTEGER
    );
    """)

def _seed_salesdata_if_empty(conn: sqlite3.Connection, cur: sqlite3.Cursor):
    cur.execute("SELECT COUNT(*) as c FROM SalesData;")
    if cur.fetchone()["c"] == 0:
        csv_path = Path("ML-Dataset.csv")
        if not csv_path.exists():
            return
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = [
                (
                    row.get("RegionName", ""),
                    row.get("CountryName", ""),
                    row.get("State", ""),
                    row.get("City", ""),
                    row.get("PostalCode", ""),
                    row.get("WarehouseAddress", ""),
                    row.get("WarehouseName", ""),
                    row.get("EmployeeName", ""),
                    row.get("EmployeeEmail", ""),
                    row.get("EmployeePhone", ""),
                    row.get("EmployeeHireDate", ""),
                    row.get("EmployeeJobTitle", ""),
                    row.get("CategoryName", ""),
                    row.get("ProductName", ""),
                    row.get("ProductDescription", ""),
                    float(row.get("ProductStandardCost") or 0),
                    float(row.get("Profit") or 0),
                    float(row.get("ProductListPrice") or 0),
                    row.get("CustomerName", ""),
                    row.get("CustomerAddress", ""),
                    int(row.get("CustomerCreditLimit") or 0),
                    row.get("CustomerEmail", ""),
                    row.get("CustomerPhone", ""),
                    row.get("Status", ""),
                    row.get("OrderDate", ""),
                    int(row.get("OrderItemQuantity") or 0),
                    float(row.get("PerUnitPrice") or 0),
                    int(row.get("TotalItemQuantity") or 0),
                )
                for row in reader
            ]
        if rows:
            cur.executemany("""
                INSERT INTO SalesData VALUES (
                    ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
                );
            """, rows)
            conn.commit()

def _create_workshopdata_from_csv(cur: sqlite3.Cursor) -> List[str]:
    csv_path = Path("workshopData.csv")
    if not csv_path.exists():
        return []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return []
        original_cols: List[str] = [c.strip() for c in reader.fieldnames]
    sanitized_cols = [_sanitize_column_name(c) for c in original_cols]
    # Deduplicate sanitized names
    seen: Dict[str, int] = {}
    unique_cols: List[str] = []
    for c in sanitized_cols:
        if c not in seen:
            seen[c] = 0
            unique_cols.append(c)
        else:
            seen[c] += 1
            unique_cols.append(f"{c}_{seen[c]}")
    cols_sql = ", ".join(f"{c} TEXT" for c in unique_cols)
    cur.execute(f"CREATE TABLE IF NOT EXISTS WorkshopData ({cols_sql});")
    return unique_cols

def _seed_workshopdata_if_empty(conn: sqlite3.Connection, cur: sqlite3.Cursor, sanitized_cols: List[str]):
    if not sanitized_cols:
        return
    cur.execute("SELECT COUNT(*) as c FROM WorkshopData;")
    if cur.fetchone()["c"] == 0:
        csv_path = Path("workshopData.csv")
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            original_cols: List[str] = reader.fieldnames or []
            # Build mapping (sanitized unique) -> original (preserving deduplication order)
            seen: Dict[str, int] = {}
            san_map: List[str] = []
            for oc in original_cols:
                s = _sanitize_column_name(oc)
                if s in seen:
                    seen[s] += 1
                    s = f"{s}_{seen[s]}"
                else:
                    seen[s] = 0
                san_map.append(s)

            rows: List[List[str]] = []
            for row in reader:
                values = [row.get(oc, "") for oc in original_cols]
                rows.append(values)

        placeholders = ", ".join(["?"] * len(sanitized_cols))
        cur.executemany(f"INSERT INTO WorkshopData VALUES ({placeholders});", rows)
        conn.commit()

def init_db():
    """Create schemas and inject CSV data if empty."""
    conn = get_connection()
    cur = conn.cursor()

    # SalesData
    _create_salesdata(cur)
    _seed_salesdata_if_empty(conn, cur)

    # WorkshopData (schema from CSV headers)
    sanitized_cols = _create_workshopdata_from_csv(cur)
    _seed_workshopdata_if_empty(conn, cur, sanitized_cols)
