from enum import StrEnum


class AgentName(StrEnum):
    """Agent identifiers. Values must match the 'name' fields in config.yaml"""

    WRITER_AGENT = "writer-agent"
    CRITIC_AGENT = "critic-agent"

AGENT_NAMES:list[str]=[
    AgentName.WRITER_AGENT.value,
    AgentName.CRITIC_AGENT.value
]