import os
import yaml

def load_narrative_prompts():
    """
    Loads prompt templates for the unified NarrativeAgent.

    YAML must include:
      - synthesis_system: for enriching background/personas/outline
      - synthesis_user: template with {background}, {personas}, {outline}
      - plot_system: for expanding to full draft
      - plot_user: template with {outline}
    """
    # project's root file structure
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    prompts_path = os.path.join(base_dir, 'prompts', 'narrative_agent.yml')

    with open(prompts_path, 'r') as f:
        data = yaml.safe_load(f)

    return (
        data.get('synthesis_system', ''),
        data.get('synthesis_user', ''),
        data.get('plot_system', ''),
        data.get('plot_user', '')
    )
