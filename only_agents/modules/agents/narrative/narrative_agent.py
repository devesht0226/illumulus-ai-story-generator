from modules.clients.llm_client import LLMClient
from modules.agents.narrative.prompts import load_narrative_prompts

class NarrativeAgent:
    """
    A unified agent that synthesizes story components and expands them into a draft.
    Combines the functionality of SynthesisAgent and PlotAgent.
    """
    def __init__(self, client: LLMClient = None):
        self.client = client or LLMClient()

        # Load prompts from a single narrative_agent.yml file
        (
            self.synthesis_system,
            self.synthesis_user,
            self.plot_system,
            self.plot_user
        ) = load_narrative_prompts()

    def generate(self, background: str, personas: str, outline: str, UUID) -> str:
        """
        Generates a complete story draft from background, personas, and outline.
        Internally performs synthesis and plot expansion.
        """
        enriched_outline = self._synthesize_outline(background, personas, outline)
        draft = self._expand_to_draft(enriched_outline , UUID)
        return draft

    def _synthesize_outline(self, background: str, personas: str, outline: str) -> str:
        user_content = self.synthesis_user.format(
            background=background,
            personas=personas,
            outline=outline
        )
        messages = [
            {"role": "system", "content": self.synthesis_system},
            {"role": "user", "content": user_content}
        ]
        return self.client.send(messages, stream=False, agent_name="NarrativeAgent-Synthesis")

    def _expand_to_draft(self, enriched_outline: str, UUID:str) -> str:
        user_content = self.plot_user.format(outline=enriched_outline , UUID = UUID)
        messages = [
            {"role": "system", "content": self.plot_system},
            {"role": "user", "content": user_content}
        ]
        return self.client.send(messages, stream=False, agent_name="NarrativeAgent-Plot")
