import asyncio
import json
import os

from agent_framework.foundry import FoundryAgent
from agent_framework.orchestrations import SequentialBuilder
from azure.identity.aio import DefaultAzureCredential
from configs.names import AgentName
from dotenv import load_dotenv

load_dotenv()

endpoint = os.getenv("PROJECT_ENDPOINT")

def create_workflow_agent(credential: DefaultAzureCredential):
    planner_agent = FoundryAgent(
        project_endpoint=endpoint,
        agent_name=AgentName.PLANNER.value,
        credential=credential
    )
    explainer_agent = FoundryAgent(
        project_endpoint=endpoint,
        agent_name=AgentName.EXPLAINER.value,
        credential=credential
    )
    quiz_maker_agent = FoundryAgent(
        project_endpoint=endpoint,
        agent_name=AgentName.QUIZ_MAKER.value,
        credential=credential
    )

    reviewer_agent = FoundryAgent(
        project_endpoint=endpoint,
        agent_name=AgentName.REVIEWER.value,
        credential=credential
    )
    workflow = SequentialBuilder(
        participants=[planner_agent, explainer_agent, quiz_maker_agent, reviewer_agent]
    ).build()
    workflow_agent = workflow.as_agent(name="Content Pipeline Agent")
    return workflow_agent


def parse_json(text: str) -> dict:
    text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    return json.loads(text)


def validate_quiz(quiz: dict) -> list[str]:
    errors = []
    questions = quiz.get("questions", [])
    if len(questions) != 5:
        errors.append(f"expected 5 questions, got {len(questions)}")
    for i, q in enumerate(questions, start=1):
        if len(q.get("options", [])) != 4:
            errors.append(f"Q{i}: expected 4 options")
        if q.get("answer") not in ("A", "B", "C", "D"):
            errors.append(f"Q{i}: answer must be A, B, C or D")
    return errors


def print_quiz(quiz: dict, show_answers: bool = True) -> None:
    line = "=" * 60
    print(f"\n{line}\n  QUIZ: {quiz['topic']}\n{line}\n")
    for i, q in enumerate(quiz["questions"], start=1):
        print(f"Q{i}. {q['question']}")
        for letter, option in zip("ABCD", q["options"]):
            print(f"    {letter}) {option}")
        print()
    if show_answers:
        print(f"{line}\n  ANSWER KEY\n{line}\n")
        for i, q in enumerate(quiz["questions"], start=1):
            print(f"Q{i}: {q['answer']}  -  {q['explanation']}")
        print()
    for note in quiz.get("review_notes", []):
        print(f"  reviewer fix: {note}")


async def main():
    async with DefaultAzureCredential() as credential:
        workflow_agent = create_workflow_agent(credential)
        print("\n✅ Quiz Maker workflow agent is now active.")
        print("\nAGENT: Choose a topic or type 'quit' to exit.")
        while True:
            try:
                user_input = (await asyncio.to_thread(input, "\nYOU: ")).strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting session...")
                break
            if not user_input:
                continue
            if user_input.lower() == "quit":
                print("\nAGENT: Goodbye!")
                break
            try:
                print("\nAGENT: Executing pipeline...")
                result = await workflow_agent.run(user_input)
                text = getattr(result, "text", str(result))
                quiz = parse_json(text)
                if errors := validate_quiz(quiz):
                    print("Quiz has structural problems:", *errors, sep="\n  - ")
                else:
                    print_quiz(quiz)
            except Exception as e:
                print(f"Error occurred: {e!s}")
                raise

if __name__ == "__main__":
    asyncio.run(main())