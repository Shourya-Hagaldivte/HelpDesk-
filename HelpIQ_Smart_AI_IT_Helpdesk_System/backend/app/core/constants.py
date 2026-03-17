
from collections import defaultdict

ALLOWED_CATEGORIES = ["Hardware", "Software", "Network", "Access", "Security"]
ALLOWED_URGENCY = ["Low", "Medium", "High"]
ALLOWED_PRIORITIES = ["Low", "Medium", "High"]
ALLOWED_STATUSES = ["Open", "In Progress", "Resolved"]

HISTORICAL_ISSUE_MAP = {
    "Printer Issue": ("Hardware", "Printer Issue"),
    "Hardware Failure": ("Hardware", "Hardware Failure"),
    "Software Issue": ("Software", "Software Issue"),
    "Email Problem": ("Software", "Email Problem"),
    "VPN Issue": ("Network", "VPN Issue"),
    "Network Issue": ("Network", "Network Issue"),
    "Access Request": ("Access", "Access Request"),
}

CATEGORY_BASE_TEAM = {
    "Hardware": "Hardware Support",
    "Software": "Software Support",
    "Network": "Network Team",
    "Access": "Access Management",
    "Security": "Security Team",
}

PRIORITY_TO_SLA = {
    "Low": 48,
    "Medium": 24,
    "High": 8,
}

JOB_LEVEL_WEIGHTS = {
    "Junior": 0.0,
    "Mid": 0.5,
    "Manager": 1.0,
    "Senior": 1.5,
}

URGENCY_WEIGHTS = {
    "Low": 1.0,
    "Medium": 2.0,
    "High": 3.0,
}

HIGH_IMPACT_KEYWORDS = [
    "urgent",
    "critical",
    "asap",
    "immediately",
    "server down",
    "production down",
    "cannot login",
    "can't login",
    "blocked",
    "vpn not working",
    "security breach",
    "phishing",
    "ransomware",
    "client meeting",
    "board meeting",
]

BROAD_IMPACT_KEYWORDS = [
    "entire team",
    "all users",
    "everyone",
    "whole floor",
    "company wide",
    "multiple people",
    "multiple users",
    "department",
]

SUGGESTION_LIBRARY = {
    "VPN Issue": [
        "Confirm the employee has a stable internet connection before reconnecting to VPN.",
        "Sign out of the VPN client, restart the device, and sign in again using SSO credentials.",
        "Clear cached VPN credentials and re-enter the username and password carefully.",
        "Validate whether the user's account is still part of the approved VPN access group.",
        "If the issue continues, reinstall or repair the VPN client for the employee's device OS.",
    ],
    "Network Issue": [
        "Check whether the issue affects Wi-Fi, LAN, or a specific internal application.",
        "Restart network adapters and renew the IP configuration.",
        "Validate office network health for the employee's location before individual troubleshooting.",
        "Run a quick DNS and gateway connectivity check from the user's machine.",
        "Escalate to the regional network queue if multiple users in the same location are affected.",
    ],
    "Access Request": [
        "Verify the exact system, role, and access level requested by the employee.",
        "Check whether manager approval or IAM workflow approval is already available.",
        "Confirm the user account is active and synced correctly in the identity provider.",
        "Apply the requested role or permission group according to access policy.",
        "Ask the employee to sign out and back in to refresh entitlements after access is granted.",
    ],
    "Software Issue": [
        "Capture the application name, version, and any visible error message.",
        "Ask the user to restart the affected application and retry the action.",
        "Check whether the problem started after an update, plugin install, or policy change.",
        "Clear local cache or temporary application data where relevant.",
        "If needed, repair or reinstall the application for the employee's operating system.",
    ],
    "Email Problem": [
        "Verify whether the issue is in Outlook/webmail, sending, receiving, or calendar sync.",
        "Check mailbox quota and server-side service health before local troubleshooting.",
        "Remove and re-add the employee's mail profile if sync is stuck.",
        "Reset cached credentials and force a fresh authentication.",
        "Escalate if the issue appears location-wide or affects multiple mailboxes.",
    ],
    "Printer Issue": [
        "Confirm whether the printer is online, powered on, and connected to the network.",
        "Re-add the printer on the employee's device and retry the print job.",
        "Check the correct printer driver for the employee's operating system.",
        "Inspect for paper, toner, or queue jam issues.",
        "If multiple users are impacted, treat it as a shared office hardware incident.",
    ],
    "Hardware Failure": [
        "Identify whether the failing hardware is a laptop, monitor, keyboard, docking station, or peripheral.",
        "Run basic power, cable, and restart checks before opening a replacement request.",
        "Collect device serial number and visible failure symptoms for asset tracking.",
        "Check warranty or spare stock availability for the employee's location.",
        "Escalate to hardware replacement workflow if physical failure is confirmed.",
    ],
    "Security": [
        "Ask the user to stop interacting with the suspicious file, email, or link immediately.",
        "Disconnect the device from risky networks if active compromise is suspected.",
        "Capture screenshots, sender details, URLs, or other evidence for the security queue.",
        "Reset passwords and invalidate active sessions if credentials may be exposed.",
        "Escalate the ticket to the security incident process with highest available urgency.",
    ],
}

DEFAULT_FALLBACK_SUGGESTIONS = [
    "Capture the exact error and business impact in one sentence.",
    "Restart the affected application or device and retry the action.",
    "Check whether the issue is isolated to one employee or affects a wider group.",
    "Validate permissions, network connectivity, and recent changes.",
    "Escalate to the assigned team with logs and screenshots if the issue persists.",
]
