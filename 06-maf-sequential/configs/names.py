from enum import StrEnum


class AgentName(StrEnum):
    """Agent identifiers. Values must match the 'name' fields in config.yaml"""

    PLANNER = "planner-agent"
    EXPLAINER = "explainer-agent"
    QUIZ_MAKER = "quiz-maker-agent"
    REVIEWER = "reviewer-agent"


PIPELINE_ORDER: tuple[AgentName, ...] = (
    AgentName.PLANNER,
    AgentName.EXPLAINER,
    AgentName.QUIZ_MAKER,
    AgentName.REVIEWER,
)