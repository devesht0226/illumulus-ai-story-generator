import re
from modules.clients.llm_client import LLMClient
from modules.agents.reflexion.prompts import load_reflexion_prompts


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
    Agent that evaluates a story and regenerates it in a loop until quality improves or max retries hit.
    """
    def __init__(self, client: LLMClient = None, max_retries: int = 2):
        self.client = client or LLMClient()
        self.max_retries = max_retries
        self.system_prompt, self.eval_template, self.revision_template = load_reflexion_prompts()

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
            feedback_response = self.client.send(messages, stream=False)
            print(f"\n📋 Evaluation Feedback:\n{feedback_response}")

            # Parse score
            score = parse_score(feedback_response)
            print(f"📝 Parsed Score: {score}")

            # Update best story if this one scored higher
            if score is not None and score > best_score:
                best_score = score
                best_story = current_story

            # Regenerate story based on feedback
            regen_prompt = self.revision_template.format(story=current_story, feedback=feedback_response)
            regen_messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": regen_prompt}
            ]
            current_story = self.client.send(regen_messages, stream=False)

        print(f"\n🏁 Best Score: {best_score}")
        
        return best_story

