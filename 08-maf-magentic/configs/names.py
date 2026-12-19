from enum import StrEnum


class AgentName(StrEnum):
    """Agent identifiers. Values must match the 'name' fields in config.yaml"""

    MANAGER_AGENT = "manager-agent"
    TUTOR_AGENT = "tutor-agent"
    QUIZ_AGENT = "quiz-agent"
    GRADER_AGENT = "grader-agent"


PARTICIPANT_AGENT_NAMES:list[str]=[
    AgentName.TUTOR_AGENT.value,
    AgentName.QUIZ_AGENT.value,
    AgentName.GRADER_AGENT.value
]