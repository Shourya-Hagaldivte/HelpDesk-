
from app.core.constants import BROAD_IMPACT_KEYWORDS, HIGH_IMPACT_KEYWORDS, JOB_LEVEL_WEIGHTS, URGENCY_WEIGHTS


def compute_priority(
    issue_description: str,
    urgency: str,
    job_level: str,
    category: str,
) -> tuple[str, list[str]]:
    text = issue_description.lower()
    score = URGENCY_WEIGHTS.get(urgency, 2.0)
    score += JOB_LEVEL_WEIGHTS.get(job_level, 0.5)

    reasons: list[str] = [f"Urgency signal: {urgency}", f"Employee level: {job_level}"]

    if category == "Security":
        score += 1.25
        reasons.append("Security tickets are weighted higher by default.")

    if any(keyword in text for keyword in HIGH_IMPACT_KEYWORDS):
        score += 1.5
        reasons.append("Critical or blocker keywords detected in issue description.")

    if any(keyword in text for keyword in BROAD_IMPACT_KEYWORDS):
        score += 1.0
        reasons.append("Possible multi-user or department impact detected.")

    if "can't" in text or "cannot" in text:
        score += 0.5
        reasons.append("User reports inability to complete work, indicating a hard blocker.")

    if score >= 4.0:
        return "High", reasons
    if score >= 2.5:
        return "Medium", reasons
    return "Low", reasons
