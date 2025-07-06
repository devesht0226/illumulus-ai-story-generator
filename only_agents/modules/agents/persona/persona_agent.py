from modules.clients.llm_client import LLMClient
from modules.agents.persona.prompts import load_persona_prompts


class PersonaAgent:
    """
    Agent responsible for generating detailed character profiles and arcs.
    """
    def __init__(self, client: LLMClient = None):
        self.client = client or LLMClient()
        self.system_prompt, self.user_template = load_persona_prompts()

    def generate_personas(self, idea: str, character_prefs: list = None) -> str:
        """
        Generate character profiles based on the story idea and character preferences.
        
        :param idea: Story premise or idea
        :param character_prefs: List of character preferences
        :return: Character profiles and arcs
        """
        # Format character preferences if provided
        prefs_text = ""
        if character_prefs:
            prefs_text = "\nCharacter Preferences:\n" + "\n".join(character_prefs)
        user_content = self.user_template.format(
            idea=idea,
            character_preferences=prefs_text
        )
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": user_content}
        ]
        personas = self.client.send(messages, stream=False, agent_name=self.__class__.__name__)
        return personas
