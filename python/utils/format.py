from pathlib import Path
import config

def load_format(filename: str, **kwargs) -> str:
    """
    Load a TXT file as a Python formatting string
    and replace its variables.
    """
    prompt_path = config.PROMPTS_DIR / filename

    template = prompt_path.read_text(encoding="utf-8")

    return template.format(**kwargs)
