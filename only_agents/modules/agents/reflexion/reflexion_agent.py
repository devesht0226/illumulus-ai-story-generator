import re
from modules.clients.llm_client import LLMClient
from modules.agents.reflexion.prompts import load_reflexion_prompts
from modules.agents.revision.revision_agent import RevisionAgent  # ⬅ Import RevisionAgent


def parse_score(feedback: str) -> int | None:
    """
    Extract the score from feedback text.

    Expects feedback to contain a line like 'Score: X/10'.

    Returns:
        int score between 0-10, or None if parsing fails.
    """
    match = re.search(r'Score:\s*(\d{1,2})/10', feedback, re.IGNORECASE)
    if match:
        score = int(match.group(1))
        if 0 <= score <= 10:
            return score
    return None


class ReflexionAgent:
    """
    Agent that evaluates a story and regenerates it using the RevisionAgent
    until quality improves or max retries are hit.
    """
    def __init__(self, client: LLMClient = None, max_retries: int = 2):
        self.client = client or LLMClient()
        self.max_retries = max_retries
        self.system_prompt, self.eval_template = load_reflexion_prompts()

        # Initialize RevisionAgent (can reuse same client)
        self.revision_agent = RevisionAgent(client=self.client)

    def improve_story(self, story: str) -> str:
        """
        Evaluate and regenerate the story for a fixed number of retries.
        Keeps track of and returns the version with the highest score.
        """
        current_story = story
        best_story = story
        best_score = -1  # Start with invalid score

        for attempt in range(1, self.max_retries + 2):
            print(f"\n🔁 Reflexion Round {attempt}")

            # Evaluate current story
            eval_prompt = self.eval_template.format(story=current_story)
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": eval_prompt}
            ]
            feedback_response = self.client.send(
                messages,
                stream=False,
                agent_name=self.__class__.__name__
            )
            print(f"\n📋 Evaluation Feedback:\n{feedback_response}")

            # Parse score
            score = parse_score(feedback_response)
            print(f"📝 Parsed Score: {score}")

            # Update best story if this one scored higher
            if score is not None and score > best_score:
                best_score = score
                best_story = current_story

            # Use RevisionAgent to regenerate story based on feedback
            current_story = self.revision_agent.revise_story(
                story=current_story,
                feedback=feedback_response
            )

        print(f"\n🏁 Best Score: {best_score}")

        return best_story
