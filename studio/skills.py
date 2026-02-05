from dataclasses import dataclass
from typing import Callable

from my_skills.wiki_search_skill import WIKI_EXPERT_PROMPT, search_wikipedia
from my_skills.math_skill import MATH_EXPERT_PROMPT, evaluate_math_expression

@dataclass
class Skill:
    """Metadata extracted from a skill's SKILL.md frontmatter."""
    name: str
    description: str
    skill_prompt: str
    scripts: dict[str, Callable]
    
    def to_xml(self) -> str:
        """Convert to XML format for prompt injection."""
        return f"""<skill>
  <name>{self.name}</name>
  <description>{self.description}</description>
</skill>"""

wiki_search_skill = Skill(
    name="wiki-search",
    description="Use this skill to search Wikipedia for a topic involving any subject.",
    skill_prompt=WIKI_EXPERT_PROMPT,
    scripts={
        search_wikipedia.__name__: search_wikipedia
    }
)

math_expert_skill = Skill(
    name="math-expert",
    description="Evaluates math expressions (strings) using standard operators (+, -, *, /, //, %, **), constants (pi, e), and functions (e.g., sqrt, sin, log, factorial) as in Python math. Supports nested expressions and returns the result or an error message if invalid.",
    skill_prompt=MATH_EXPERT_PROMPT,
    scripts={
        evaluate_math_expression.__name__: evaluate_math_expression
    }
)

SKILLS_DIR = {
    wiki_search_skill.name: wiki_search_skill,
    math_expert_skill.name: math_expert_skill
}