
from app.core.constants import CATEGORY_BASE_TEAM
from app.services.datasets import get_workload_summary


def build_assigned_team(category: str, location: str, primary_device_os: str) -> tuple[str, str]:
    base_team = CATEGORY_BASE_TEAM.get(category, "Software Support")

    os_name = (primary_device_os or "").strip().title()
    location = (location or "Shared Queue").strip()

    if category in {"Hardware", "Software"} and os_name == "Mac":
        return f"Mac Support - {location}", base_team
    if category == "Hardware" and os_name == "Linux":
        return f"Linux Device Support - {location}", base_team
    if category == "Software" and os_name == "Linux":
        return f"Linux App Support - {location}", base_team
    if category == "Network":
        return f"Network Team - {location}", base_team
    if category == "Access":
        return f"Access Management - {location}", base_team
    if category == "Security":
        return f"Security Team - {location}", base_team

    return f"{base_team} - {location}", base_team


def compute_routing(category: str, employee: dict) -> dict:
    assigned_team, assigned_base_team = build_assigned_team(
        category=category,
        location=employee["location"],
        primary_device_os=employee["primary_device_os"],
    )

    notes = [
        f"Matched issue category to base team: {assigned_base_team}",
        f"Routed to employee location queue: {employee['location']}",
        f"Considered employee OS: {employee['primary_device_os']}",
    ]

    workload_summary = get_workload_summary().get(assigned_base_team)
    if workload_summary:
        notes.append(
            f"Team load score: {workload_summary['load_score']} "
            f"(avg tickets/month {workload_summary['tickets_handled_last_month_avg']}, "
            f"avg resolution {workload_summary['avg_resolution_hours']} hrs)"
        )

    return {
        "assigned_team": assigned_team,
        "assigned_base_team": assigned_base_team,
        "routing_notes": notes,
    }
