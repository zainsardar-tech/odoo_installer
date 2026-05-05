from rich.theme import Theme
from rich.style import Style

DARK_THEME = Theme({
    "info": "dim cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "highlight": "bold magenta",
    "banner": "bold blue",
    "progress.description": "green",
    "progress.percentage": "cyan",
})

LIGHT_THEME = Theme({
    "info": "dim blue",
    "warning": "dark_orange",
    "error": "bold red",
    "success": "bold green4",
    "highlight": "bold purple",
    "banner": "bold navy_blue",
    "progress.description": "blue",
    "progress.percentage": "purple",
})

def get_theme(theme_name: str = "dark"):
    """Return Rich theme based on name"""
    return DARK_THEME if theme_name == "dark" else LIGHT_THEME
