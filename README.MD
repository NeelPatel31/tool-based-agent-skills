# Agent Skills - Progressive Disclosure mini-project

This project implements **Progressive Disclosure** (also known as **Agent Skills**), an approach created by Anthropic for efficiently managing context in AI agents. This mini-project demonstrates a tool-based implementation of skills using LangGraph and LangSmith Studio.

## What is Progressive Disclosure (Skills)?

Progressive Disclosure is a context management strategy that allows AI agents to efficiently access specialized knowledge and capabilities on-demand, rather than loading everything into context upfront. This approach keeps agents fast and responsive while giving them access to detailed instructions and resources when needed.

### How It Works

The progressive disclosure pattern follows three stages:

1. **Discovery** (Startup): Agents load only the name and description of each available skill (~100 tokens per skill), just enough metadata to know when a skill might be relevant.

2. **Activation** (On-Demand): When a task matches a skill's description, the agent loads the full `SKILL.md` instructions into context (< 5000 tokens recommended).

3. **Execution** (As Needed): The agent follows the instructions, optionally loading referenced files or executing bundled code/scripts as needed.

This approach dramatically reduces initial context size while providing agents with deep, specialized knowledge when required.

## Integration Approaches

There are two main approaches to implementing skills:

### 1. File-Based Skills
- Agents operate within a computer environment (bash/unix)
- Skills are activated when models issue shell commands like `cat /path/to/my-skill/SKILL.md`
- Bundled resources are accessed through shell commands
- Most capable option, but requires a filesystem environment

### 2. Tool-Based Skills (This Implementation)
- Agents function without a dedicated computer environment
- Implement tools allowing models to trigger skills and access bundled assets
- More portable and suitable for cloud/serverless deployments
- This mini-project uses this approach

## Scope of Skills

A skill is a directory containing at minimum a `SKILL.md` file, with optional supporting directories:

```
my-skill/
├── SKILL.md          # Required: instructions + metadata (YAML frontmatter + Markdown)
├── scripts/          # Optional: executable code
├── references/       # Optional: documentation and reference materials
└── assets/           # Optional: templates, resources, and other files
```

### SKILL.md Structure

Every skill starts with a `SKILL.md` file containing:

- **YAML Frontmatter** (required):
  - `name`: A short identifier for the skill
  - `description`: When to use this skill

- **Markdown Body**: Contains the actual instructions with no specific restrictions on structure or content. Typically includes:
  - When to use this skill
  - Step-by-step instructions
  - Script descriptions and usage
  - Examples and best practices

### Scripts

Scripts are executable functions that can be called by the agent when using a skill. They provide programmatic capabilities beyond text instructions, such as:
- API calls
- Data processing
- Calculations
- External service integrations

### Assets

Assets are static resources like templates, configuration files, or other supporting materials that the skill may reference.

### References

Reference materials provide additional documentation, examples, or detailed information that supplements the main `SKILL.md` instructions.

## What Has Been Implemented

This mini-project implements **tool-based skills** with the following features:

### Architecture

- **LangGraph Agent**: Built using LangGraph's `create_agent` with custom middleware
- **Skill Middleware**: Injects skill metadata into the system prompt at startup
- **Tool-Based Activation**: Tools enable skill interaction:
  - `load_skill`: Loads a skill's full instructions when needed
  - `execute_skill_script`: Executes scripts bundled with skills

### Implemented Skills

1. **wiki-search**
   - Description: Search Wikipedia for topics involving any subject
   - Script: `search_wikipedia` - Searches Wikipedia with configurable language, metadata loading, and result count
   - Use cases: Finding facts, definitions, explanations, history, and context

2. **math-expert**
   - Description: Solve math problems and evaluate mathematical expressions
   - Script: `evaluate_math_expression` - Evaluates math expressions using standard operators, constants (pi, e), and functions (sqrt, sin, log, factorial, etc.)
   - Use cases: Calculations, formulas, mathematical problem-solving

### Key Components

- **`agent.py`**: Main agent implementation with skill middleware and tools
- **`skills.py`**: Skill registry that imports and organizes skills from `my_skills/`
- **`my_skills/`**: Directory containing individual skill implementations
  - Each skill is a separate Python file (e.g., `wiki_search_skill.py`, `math_skill.py`)
  - Each skill file contains the skill prompt, script implementations, and Pydantic schemas
- **State Management**: Tracks active skills and messages through conversation
- **Error Handling**: Graceful error handling for skill loading and script execution

## Prerequisites

- Python 3.11 or higher
- Azure OpenAI API access
- LangSmith account (for LangSmith Studio)

## Installation

1. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r studio/requirements.txt
   ```

## Environment Configuration

Create a `.env` file in the `studio/` directory with the following environment variables:

```env
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_MODEL=your_model_name
AZURE_OPENAI_API_VERSION=your_api_version
AZURE_OPENAI_API_ENDPOINT=your_azure_endpoint

# LangSmith Configuration (optional, for tracing)
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=project_name
```

## Running the Project

1. **Activate the virtual environment**:
   ```bash
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Navigate to the studio directory**:
   ```bash
   cd studio
   ```

3. **Run LangGraph Studio**:
   ```bash
   langgraph dev
   ```

4. **Access LangSmith Studio**:
   - The command will start a local server (typically at `http://localhost:8123`)
   - Open the provided URL in your browser
   - You'll see the LangSmith Studio chat UI where you can interact with the agent

## Usage

Once LangSmith Studio is running, you can interact with the agent through the chat interface. The agent will:

1. **Automatically discover available skills** at startup (wiki-search and math-expert)
2. **Suggest relevant skills** based on your queries
3. **Load skills on-demand** when you ask questions that match a skill's description
4. **Execute scripts** when needed to perform actions like searching Wikipedia or evaluating math expressions

### Example Queries

- **Wikipedia Search**: "Tell me about quantum computing" or "What is the history of Python programming language?"
- **Math Problems**: "Calculate sin(pi/4) + sqrt(2) * 3" or "What is the factorial of 10?"

## Project Structure

```
Agent-Skills/
├── README.MD              # This file
├── studio/
│   ├── agent.py           # Main agent implementation
│   ├── skills.py          # Skill registry and definitions
│   ├── my_skills/         # Individual skill implementations
│   │   ├── wiki_search_skill.py  # Wikipedia search skill
│   │   └── math_skill.py         # Math evaluation skill
│   ├── requirements.txt   # Python dependencies
│   ├── langgraph.json     # LangGraph configuration
│   └── .env               # Environment variables (create this)
└── venv/                  # Virtual environment (created during setup)
```

## How Skills Work in This Implementation

1. **Startup**: The `SkillMiddleware` extracts skill metadata (name and description) from all skills and injects them into the system prompt as XML-formatted skill listings.

2. **Skill Discovery**: The agent sees available skills in its system prompt and can suggest them to users or automatically select them based on the query.

3. **Skill Activation**: When a skill is needed, the agent calls the `load_skill` tool, which:
   - Loads the full `SKILL.md` content (skill prompt)
   - Updates the agent's state with the active skill
   - Returns the skill instructions to the agent

4. **Script Execution**: When the agent needs to perform an action, it calls `execute_skill_script` with:
   - The active skill name
   - The script name to execute
   - Arguments for the script (as a dictionary)
   - The tool returns results and can update agent state

## Extending the Project

To add new skills:

1. **Create a new skill file** in `studio/my_skills/` directory (e.g., `my_skill.py`):
   ```python
   from pydantic import BaseModel, Field
   
   # Define the skill prompt with YAML frontmatter
   MY_SKILL_PROMPT = """---
   name: my-skill
   description: When to use this skill
   ---
   
   # My Skill
   
   Instructions and details...
   
   ## Scripts:
   1.) my_script:
       When to use:
       - Description of when to use this script
       
       args:
           - arg1(str): Description of arg1 (required)
           - arg2(int): Description of arg2 (default: 10, optional)
       returns:
           - result(str): Description of return value
       raises:
           - error(str): Description of potential errors
   """
   
   # Define Pydantic schema for script validation
   class MyScriptSchema(BaseModel):
       arg1: str = Field(..., description="Description of arg1")
       arg2: int = Field(default=10, description="Description of arg2")
   
   # Implement the script function
   async def my_script(arg1: str, arg2: int = 10) -> dict:
       """
       When to use:
       - Description of when to use this script
       
       args:
           - arg1(str): Description of arg1
           - arg2(int): Description of arg2 (default: 10)
       returns:
           - result(str): Description of return value
       raises:
           - error(str): Description of potential errors
       """
       try:
           # Validate arguments using schema
           schema = MyScriptSchema.model_validate({
               "arg1": arg1,
               "arg2": arg2
           })
           
           # Implementation
           result = f"Processed {arg1} with {arg2}"
           
           return {
               "message": result,
               "state_update": {
                   "my_result": result  # Optional state updates
               }
           }
       except Exception as e:
           return {
               "message": f"Error: {str(e)}",
               "state_update": {}
           }
   ```

2. **Register the skill** in `studio/skills.py`:
   ```python
   from my_skills.my_skill import MY_SKILL_PROMPT, my_script
   
   my_skill = Skill(
       name="my-skill",
       description="When to use this skill",
       skill_prompt=MY_SKILL_PROMPT,
       scripts={"my_script": my_script}
   )
   
   SKILLS_DIR = {
       wiki_search_skill.name: wiki_search_skill,
       math_expert_skill.name: math_expert_skill,
       my_skill.name: my_skill  # Add your skill
   }
   ```

3. **Restart LangGraph Studio** to load the new skill.

## References

- [Agent Skills Specification](https://agentskills.io/specification)
- [What are Skills?](https://agentskills.io/what-are-skills)
- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangSmith Studio](https://docs.smith.langchain.com/)

## License

This is a mini-project implementation for educational and research purposes.
