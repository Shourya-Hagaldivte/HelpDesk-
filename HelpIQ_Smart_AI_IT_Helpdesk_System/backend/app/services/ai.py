
from __future__ import annotations

from typing import Any

from app.core.constants import DEFAULT_FALLBACK_SUGGESTIONS, SUGGESTION_LIBRARY
from app.core.config import settings
from app.schemas.ticket import ResolutionSuggestionOutput, TicketClassificationOutput

try:
    from openai import OpenAI
except Exception:  # pragma: no cover - allows project to run without SDK installed yet
    OpenAI = None


CLASSIFICATION_PROMPT = '''
You are an enterprise IT triage engine.
Read the employee context and ticket description.
Return a JSON object with:
- category: one of Hardware, Software, Network, Access, Security
- subcategory: a short and useful subcategory
- urgency: Low, Medium, or High
- summary: a single sentence business-ready summary under 25 words
- confidence: a number from 0 to 1
Use employee location, department, job level, and operating system when useful.
'''

RESOLUTION_PROMPT = '''
You are an IT support copilot.
Generate concise, practical enterprise helpdesk next steps.
Return:
- short_explanation: one short sentence
- steps: 3 to 6 short action steps
Keep steps safe, non-destructive, and relevant to the operating system and team.
'''


class AIService:
    def __init__(self) -> None:
        self.client = None
        if OpenAI is not None and settings.openai_api_key:
            self.client = OpenAI(
                api_key=settings.openai_api_key,
                timeout=settings.openai_timeout_seconds,
            )

    @property
    def enabled(self) -> bool:
        return self.client is not None

    def _heuristic_classify(self, issue_description: str, employee: dict[str, Any]) -> tuple[TicketClassificationOutput, str]:
        text = issue_description.lower()

        if any(keyword in text for keyword in ["phishing", "malware", "virus", "security", "breach", "suspicious"]):
            output = TicketClassificationOutput(
                category="Security",
                subcategory="Security Incident",
                urgency="High",
                summary="Possible security incident reported by employee.",
                confidence=0.92,
            )
            return output, "heuristic"

        if any(keyword in text for keyword in ["password", "login", "access", "permission", "account locked", "unlock", "role"]):
            output = TicketClassificationOutput(
                category="Access",
                subcategory="Access Request" if "request" in text or "need" in text else "Login / Permission Issue",
                urgency="High" if ("cannot" in text or "can't" in text or "locked" in text) else "Medium",
                summary="Employee needs account or permission help.",
                confidence=0.9,
            )
            return output, "heuristic"

        if any(keyword in text for keyword in ["vpn", "wifi", "wi-fi", "network", "internet", "latency", "dns", "router"]):
            output = TicketClassificationOutput(
                category="Network",
                subcategory="VPN Issue" if "vpn" in text else "Network Issue",
                urgency="High" if ("down" in text or "urgent" in text or "cannot" in text or "can't" in text) else "Medium",
                summary="Employee is facing a connectivity or VPN issue.",
                confidence=0.9,
            )
            return output, "heuristic"

        if any(keyword in text for keyword in ["printer", "laptop", "screen", "display", "keyboard", "mouse", "battery", "dock", "hardware", "broken"]):
            output = TicketClassificationOutput(
                category="Hardware",
                subcategory="Printer Issue" if "printer" in text else "Hardware Failure",
                urgency="Medium",
                summary="Employee reported a hardware or peripheral problem.",
                confidence=0.88,
            )
            return output, "heuristic"

        if any(keyword in text for keyword in ["outlook", "email", "mailbox", "excel", "word", "teams", "software", "application", "app", "install", "update", "sap"]):
            subcategory = "Email Problem" if any(word in text for word in ["outlook", "email", "mailbox"]) else "Software Issue"
            output = TicketClassificationOutput(
                category="Software",
                subcategory=subcategory,
                urgency="Medium" if any(word in text for word in ["error", "crash", "cannot", "can't", "issue"]) else "Low",
                summary="Employee is facing an application or software problem.",
                confidence=0.85,
            )
            return output, "heuristic"

        output = TicketClassificationOutput(
            category="Software",
            subcategory="General Software Issue",
            urgency="Medium",
            summary=f"{employee['department']} employee reported a technical issue requiring triage.",
            confidence=0.64,
        )
        return output, "heuristic"

    async def classify_ticket(self, issue_description: str, employee: dict[str, Any]) -> tuple[TicketClassificationOutput, str]:
        if not self.enabled:
            return self._heuristic_classify(issue_description, employee)

        user_payload = f"""
        Employee context:
        - employee_id: {employee['employee_id']}
        - department: {employee['department']}
        - location: {employee['location']}
        - job_level: {employee['job_level']}
        - primary_device_os: {employee['primary_device_os']}

        Ticket description:
        {issue_description}
        """

        try:
            response = self.client.responses.parse(
                model=settings.openai_model,
                input=[
                    {"role": "system", "content": CLASSIFICATION_PROMPT},
                    {"role": "user", "content": user_payload},
                ],
                text_format=TicketClassificationOutput,
            )
            parsed = response.output_parsed
            if parsed is not None:
                return parsed, "openai"
        except Exception:
            pass

        return self._heuristic_classify(issue_description, employee)

    def _fallback_suggestions(self, ticket: dict[str, Any]) -> tuple[ResolutionSuggestionOutput, str]:
        subcategory = ticket.get("subcategory")
        category = ticket.get("category")
        steps = (
            SUGGESTION_LIBRARY.get(subcategory)
            or SUGGESTION_LIBRARY.get(category)
            or DEFAULT_FALLBACK_SUGGESTIONS
        )

        explanation = (
            f"Suggested actions for {subcategory or category} on {ticket['employee']['primary_device_os']} "
            f"devices in {ticket['employee']['location']}."
        )

        return ResolutionSuggestionOutput(
            short_explanation=explanation,
            steps=steps[:5],
        ), "knowledge_base"

    async def generate_resolution_steps(self, ticket: dict[str, Any]) -> tuple[ResolutionSuggestionOutput, str]:
        if not self.enabled:
            return self._fallback_suggestions(ticket)

        user_payload = f"""
        Ticket details:
        - ticket_id: {ticket['ticket_id']}
        - employee_id: {ticket['employee_id']}
        - department: {ticket['employee']['department']}
        - location: {ticket['employee']['location']}
        - job_level: {ticket['employee']['job_level']}
        - device_os: {ticket['employee']['primary_device_os']}
        - category: {ticket['category']}
        - subcategory: {ticket['subcategory']}
        - priority: {ticket['priority']}
        - assigned_team: {ticket['assigned_team']}
        - issue: {ticket['issue_description']}
        """

        try:
            response = self.client.responses.parse(
                model=settings.openai_model,
                input=[
                    {"role": "system", "content": RESOLUTION_PROMPT},
                    {"role": "user", "content": user_payload},
                ],
                text_format=ResolutionSuggestionOutput,
            )
            parsed = response.output_parsed
            if parsed is not None:
                return parsed, "openai"
        except Exception:
            pass

        return self._fallback_suggestions(ticket)


ai_service = AIService()
