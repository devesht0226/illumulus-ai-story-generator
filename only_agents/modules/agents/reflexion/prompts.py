import os
import yaml


def load_reflexion_prompts():
    """
    Load the Reflexion Agent's prompts using scoring-based evaluation.
    
    Returns:
        - system prompt (str)
        - evaluation template (str)
        - revision template (str)
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    prompts_path = os.path.join(base_dir, 'prompts', 'reflexion_agent.yml')

    with open(prompts_path, 'r') as f:
        data = yaml.safe_load(f)

    system_prompt = data.get('system', '')
    evaluation_template = data.get('evaluation', '')
    #revision_template = data.get('revision', '')

    return system_prompt, evaluation_template, #revision_template
