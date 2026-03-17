
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

from app.core.config import settings
from app.core.constants import HISTORICAL_ISSUE_MAP, PRIORITY_TO_SLA


def _load_csv(filename: str) -> pd.DataFrame:
    data_path = Path(settings.data_dir) / filename
    if not data_path.exists():
        raise FileNotFoundError(f"Required dataset file is missing: {data_path}")
    return pd.read_csv(data_path)


@lru_cache(maxsize=1)
def get_employees() -> dict[str, dict[str, Any]]:
    df = _load_csv("employees.csv")
    records = df.to_dict(orient="records")
    return {record["employee_id"]: record for record in records}


@lru_cache(maxsize=1)
def get_it_teams() -> list[dict[str, Any]]:
    return _load_csv("it_teams.csv").to_dict(orient="records")


@lru_cache(maxsize=1)
def get_sla_targets() -> dict[str, int]:
    df = _load_csv("sla_targets.csv")
    raw = {row["priority"]: int(row["target_resolution_hours"]) for _, row in df.iterrows()}
    mapped = {
        "Low": raw.get("Low", PRIORITY_TO_SLA["Low"]),
        "Medium": raw.get("Medium", PRIORITY_TO_SLA["Medium"]),
        "High": raw.get("High", PRIORITY_TO_SLA["High"]),
    }
    return mapped


@lru_cache(maxsize=1)
def get_workload_summary() -> dict[str, dict[str, float]]:
    df = _load_csv("technician_workload.csv")
    grouped = (
        df.groupby("team")[["tickets_handled_last_month", "avg_resolution_hours"]]
        .mean()
        .round(2)
        .reset_index()
    )
    results = {}
    for _, row in grouped.iterrows():
        results[row["team"]] = {
            "tickets_handled_last_month_avg": float(row["tickets_handled_last_month"]),
            "avg_resolution_hours": float(row["avg_resolution_hours"]),
            "load_score": round(
                float(row["tickets_handled_last_month"]) / max(float(row["avg_resolution_hours"]), 1.0),
                2,
            ),
        }
    return results


@lru_cache(maxsize=1)
def get_historical_tickets_df() -> pd.DataFrame:
    df = _load_csv("tickets.csv")
    for column in ["created_time", "assigned_time", "resolved_time"]:
        df[column] = pd.to_datetime(df[column], errors="coerce")
    return df


@lru_cache(maxsize=1)
def get_ticket_reassignments_df() -> pd.DataFrame:
    return _load_csv("ticket_reassignments.csv")


def get_employee(employee_id: str) -> dict[str, Any] | None:
    return get_employees().get(employee_id)


def get_sla_target(priority: str) -> int:
    return int(get_sla_targets().get(priority, PRIORITY_TO_SLA["Medium"]))


def map_historical_issue(issue_name: str) -> tuple[str, str]:
    return HISTORICAL_ISSUE_MAP.get(issue_name, ("Software", issue_name or "General Issue"))
