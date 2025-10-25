"""
Template engine for generating output files
"""

from pathlib import Path
from typing import Dict, Any


class TemplateEngine:
    """
    Simple template engine with placeholder substitution
    """

    def __init__(self, templates_dir: Path):
        """
        Initialize template engine

        Args:
            templates_dir: Directory containing template files
        """
        self.templates_dir = Path(templates_dir)

    def render_template(self, template_name: str, variables: Dict[str, Any]) -> str:
        """
        Render a template with variable substitution

        Args:
            template_name: Name of template file
            variables: Dictionary of variable name -> value

        Returns:
            Rendered template string
        """
        template_path = self.templates_dir / template_name

        if not template_path.exists():
            raise FileNotFoundError(f"Template not found: {template_path}")

        with open(template_path, 'r', encoding='utf-8') as f:
            template = f.read()

        # Replace all placeholders
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            template = template.replace(placeholder, str(value))

        return template

    @staticmethod
    def render_string_template(template: str, variables: Dict[str, Any]) -> str:
        """
        Render a template string with variable substitution

        Args:
            template: Template string
            variables: Dictionary of variable name -> value

        Returns:
            Rendered string
        """
        result = template
        for key, value in variables.items():
            placeholder = f"{{{{{key}}}}}"
            result = result.replace(placeholder, str(value))

        return result
