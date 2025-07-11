from modules.clients.llm_client import LLMClient
from modules.agents.persona.prompts import load_persona_prompts

class PersonaAgent:
    """
    Agent responsible for generating detailed character profiles and arcs.
    """
    def __init__(self, client: LLMClient = None):
        self.client = client or LLMClient()
        self.system_prompt, self.user_template = load_persona_prompts()
        # Optional fallback values (to be set externally)
        self.fallback_character_name = "Unknown"
        self.fallback_character_age = "Unknown"

    def generate_personas(self, idea: str, character_prefs: list = None) -> str:
        """
        Generate character profiles based on the story idea and character preferences.
        
        :param idea: Story premise or idea
        :param character_prefs: List of character preferences
        :return: Character profiles and arcs (raw string)
        """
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

        # Inject fallback values if 'Unknown' is in the output
        personas = self._inject_fallbacks(personas)
        return personas

    def _inject_fallbacks(self, personas: str) -> str:
        """
        Replace 'Unknown' fields with fallbacks if present.
        """
        personas = personas.replace("Name: Unknown", f"Name: {self.fallback_character_name}")
        personas = personas.replace("Age: Unknown", f"Age: {self.fallback_character_age}")
        if "Role: Unknown" in personas:
            personas = personas.replace("Role: Unknown", "Role: Protagonist")
        return personas
