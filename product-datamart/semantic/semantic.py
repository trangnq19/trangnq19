"""A small semantic layer: metrics are declared in YAML and compiled to SQL.

No consumer writes metric SQL by hand. They call get_metric(), so a definition
changes in exactly one file and every surface moves together.
"""
import re
from pathlib import Path

import yaml

HERE = Path(__file__).parent
TABLES = yaml.safe_load((HERE / "tables.yaml").read_text())
DIMS = yaml.safe_load((HERE / "dimensions.yaml").read_text())
METRICS = {k: v for k, v in yaml.safe_load((HERE / "metrics.yaml").read_text()).items()
           if not k.startswith("_")}


class SemanticError(ValueError):
    pass


def compile_metric(name, start, end, by=()):
    """Return the SQL for one metric, one period range and zero or more dimensions."""
    if name not in METRICS:
        raise SemanticError(f"unknown metric {name!r}; known: {sorted(METRICS)}")
    m = METRICS[name]
    table = TABLES[m["table"]]
    cols = [f"{table['period']} AS month"]
    for d in by:
        if d not in DIMS or m["table"] not in DIMS[d]["columns"]:
            raise SemanticError(f"{name} cannot be cut by {d!r}")
        cols.append(f"{DIMS[d]['columns'][m['table']]} AS {d}")
    where = [f"{table['partition']} BETWEEN DATE '{start}' AND DATE '{end}'"] + list(m.get("filters", []))
    keys = ", ".join(str(i + 1) for i in range(len(cols)))
    return (f"SELECT {', '.join(cols)}, {m['expr']} AS {name}\n"
            f"FROM {m['table']}\n"
            f"WHERE {' AND '.join(where)}\n"
            f"GROUP BY {keys}\nORDER BY {keys}")


def check_sql(sql):
    """Guardrails for any SQL that goes through the layer. Returns a list of violations."""
    problems = []
    flat = " ".join(sql.split())
    if not re.match(r"(?i)^\s*(select|with)\b", flat):
        problems.append("only SELECT is allowed")
    if re.search(r"(?i)select\s+\*", flat):
        problems.append("SELECT * is not allowed")
    used = set(re.findall(r"(?i)\b(?:from|join)\s+([a-z_][a-z0-9_]*)", flat))
    for t in sorted(used - set(TABLES)):
        problems.append(f"table {t!r} is not in the registry")
    for t in sorted(used & set(TABLES)):
        if not re.search(rf"(?i)\b{TABLES[t]['partition']}\b\s*(between|>=|>|=)", flat):
            problems.append(f"{t} needs a filter on its partition column {TABLES[t]['partition']}")
    return problems


def run_sql(con, sql):
    problems = check_sql(sql)
    if problems:
        raise SemanticError("; ".join(problems))
    cur = con.execute(sql)
    cols = [c[0] for c in cur.description]
    return [dict(zip(cols, r)) for r in cur.fetchall()]


def get_metric(con, name, start, end, by=()):
    return run_sql(con, compile_metric(name, start, end, by))


def total(con, name, start, end):
    """The total for a period. Additive metrics may be summed from parts;
    non-additive ones are always recomputed, never added up."""
    rows = get_metric(con, name, start, end)
    if METRICS[name]["additive"]:
        return sum(r[name] for r in rows)
    if len(rows) > 1:
        raise SemanticError(f"{name} is not additive: ask for one month at a time")
    return rows[0][name] if rows else 0
