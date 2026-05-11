import json
import importlib.util
from pathlib import Path
from functools import lru_cache

_PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"


@lru_cache(maxsize=32)
def _load_prompt_file(key: str) -> str:
    """Charge le template depuis {key}.py (variable `instruction`) ou {key}.json."""
    py_path = _PROMPTS_DIR / f"{key}.py"
    if py_path.exists():
        spec = importlib.util.spec_from_file_location(key, py_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return getattr(module, "instruction", "")

    # json_path = _PROMPTS_DIR / f"{key}.json"
    # if json_path.exists():
    #     with open(json_path, encoding="utf-8") as f:
    #         data = json.load(f)
    #     return data.get("instruction", "")

    raise FileNotFoundError(f"Fichier de prompt introuvable : {key}.py / {key}.json")


def get_prompt(key: str, **kwargs) -> str:
    """
    Retourne le template du prompt pour la clé donnée, avec les placeholders remplacés.
    Charge le fichier prompts/{key}.json.

    :param key: Clé du prompt = nom du fichier sans .json (ex: contact_extraction, classification).
    :param kwargs: Valeurs pour les placeholders du template (ex: text=..., question=...).
    :return: Chaîne du prompt formatée.
    """
    template = _load_prompt_file(key)
    if kwargs:
        return template.format(**kwargs)
    return template
