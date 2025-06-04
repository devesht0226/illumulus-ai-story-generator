import os
import yaml


def load_reflexion_prompts():
    """
    Load prompts for reflexion agent:
    - system: evaluation logic
    - evaluation: how to evaluate the story
    - revision: how to revise the story
    - feedback: LLM feedback prompt
    """
    base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    prompts_path = os.path.join(base_dir, 'prompts', 'reflexion_agent.yml')

    with open(prompts_path, 'r') as f:
        data = yaml.safe_load(f)

    return (
        data.get('system', ''),
        data.get('evaluation', ''),
        data.get('revision', ''),
        data.get('feedback', '')
    )
