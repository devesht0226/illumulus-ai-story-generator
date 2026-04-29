import re
from modules.clients.llm_client import LLMClient
from modules.agents.reflexion.prompts import load_reflexion_prompts


def parse_score(feedback: str) -> float | None:
    """
    Extract the score from feedback text, formatted as 'Score: X/10'.
    """
    match = re.search(r'Score:\s*(\d{1,2}(?:\.\d+)?)/10', feedback, re.IGNORECASE)
    if match:
        score = float(match.group(1))
        if 0 <= score <= 10:
            return score
    return None


class ReflexionAgent:
    """
    Agent that evaluates and improves a story using LLM and human feedback,
    repeating the process until the story scores ≥ 9 or retry limit is reached.
    """
    def __init__(self, client: LLMClient = None, max_retries: int = 1):
        self.client = client or LLMClient()
        self.max_retries = max_retries
        self.system_prompt, self.eval_template, self.revision_template, self.feedback_prompt = load_reflexion_prompts()

    def get_llm_feedback(self, story: str) -> str:
        """
        Get LLM-generated feedback using the feedback prompt.
        """
        user_content = self.feedback_prompt.format(story=story)
        messages = [
            {"role": "system", "content": "You are a helpful story critique assistant."},
            {"role": "user", "content": user_content}
        ]
        return self.client.send(messages, stream=False, agent_name="LLMFeedback")

    # def get_human_feedback(self) -> str:
    #     """
    #     Prompt user via CLI to enter human feedback line by line. Terminates on 'END'.
    #     """
    #     print("\n--- Human Feedback ---")
    #     lines = []
    #     print("Enter your feedback. Type 'END' on a new line to finish.")
    #     while True:
    #         try:
    #             line = input()
    #         except EOFError:
    #             break
    #         if line.strip().upper() == 'END':
    #             break
    #         lines.append(line)
    #     return "\n".join(lines)

    def improve_story(self, story: str, user_id: str, human_feedback: str = "") -> str:
        """
        Self-reflective improvement loop using LLM + human feedback.
        """
        print("\n📋 Gathering feedback...")
        llm_feedback = self.get_llm_feedback(story)
        print(f"\n🤖 LLM Feedback:\n{llm_feedback}")

        if human_feedback is None:
            human_feedback = ""
        print(f"\n🧑 Human Feedback:\n{human_feedback}")

        combined_feedback = f"{llm_feedback}\n\n{human_feedback}"

        current_story = story
        best_story = story
        best_score = -1.0

        attempts = max(1, self.max_retries)
        for attempt in range(1, attempts + 1):
            print(f"\n🔁 Reflexion Round {attempt}")

            # Revise story using combined feedback.
            # The revision prompt requires UUID; keep story context available as well.
            revision_prompt = self.revision_template.format(
                story=current_story,
                feedback=combined_feedback,
                UUID=user_id,
            )
            messages = [
                {"role": "system", "content": "You are a story rewriting assistant."},
                {"role": "user", "content": revision_prompt}
            ]
            revised_story = self.client.send(messages, stream=False, agent_name="ReflexionRewriter")
            if revised_story:
                current_story = revised_story

            eval_prompt = self.eval_template.format(story=current_story)
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": eval_prompt}
            ]
            feedback_response = self.client.send(messages, stream=False, agent_name="ReflexionEvaluator")
            print(f"\n📋 Evaluation Feedback:\n{feedback_response}")

            score = parse_score(feedback_response)
            print(f"📝 Parsed Score: {score}")

            if score is not None and score > best_score:
                best_score = score
                best_story = current_story

            if score is not None and score >= 9:
                print("✅ Desired score reached (≥ 9). Stopping early.")
                break

        print(f"\n🏁 Best Score Achieved: {best_score}")
        return best_story if best_score >= 0 else current_story
