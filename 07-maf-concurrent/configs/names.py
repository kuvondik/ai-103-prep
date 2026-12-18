from enum import StrEnum


class AgentName(StrEnum):
    """Agent identifiers. Values must match the 'name' fields in config.yaml"""

    SUMMARY_AGENT = "summary-agent"
    FLASHCARD_AGENT = "flashcard-agent"
    EXAM_TRAPS_AGENT = "exam-traps-agent"


AGENT_NAMES:list[str]=[
    AgentName.SUMMARY_AGENT.value,
    AgentName.FLASHCARD_AGENT.value,
    AgentName.EXAM_TRAPS_AGENT.value
]