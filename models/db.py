"""
DB helpers with loud console logging of every query:
- qexec(): executes SQL, prints SQL + params, prints OK/commit or ERROR
- qfetchall/qfetchone/qcommit shortcuts
"""
import sys
import mysql.connector
from mysql.connector import Error
from config import DB_CONFIG

def get_conn():
    return mysql.connector.connect(**DB_CONFIG)

def _print_sql(sql, params):
    print("\n--- SQL EXEC --------------------------------")
    print(sql.strip())
    if params:
        print("PARAMS:", params)
    else:
        print("PARAMS: None")

def qexec(sql, params=None, fetch=None, commit=False):
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    try:
        _print_sql(sql, params)
        cur.execute(sql, params or ())
        data = None
        if fetch == "one":
            data = cur.fetchone()
        elif fetch == "all":
            data = cur.fetchall()
        if commit:
            conn.commit()
            print("STATUS: ✅ OK (committed)")
        else:
            print("STATUS: ✅ OK")
        return data
    except Exception as e:
        try:
            conn.rollback()
        except Exception:
            pass
        print(f"STATUS: ❌ ERROR -> {e}", file=sys.stderr)
        raise
    finally:
        cur.close()
        conn.close()

def qfetchall(sql, params=None):
    return qexec(sql, params, fetch="all")

def qfetchone(sql, params=None):
    return qexec(sql, params, fetch="one")

def qcommit(sql, params=None):
    return qexec(sql, params, commit=True)
