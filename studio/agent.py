import os
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage
from langchain_openai import AzureChatOpenAI
from langchain.tools import tool, ToolRuntime
from langchain.messages import ToolMessage
from langchain.agents import create_agent
from langgraph.types import Command
from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated, TypedDict, Optional
from langgraph.graph.message import add_messages

from langchain.agents.middleware import ModelRequest, ModelResponse, AgentMiddleware
from langchain.messages import SystemMessage
from typing import Callable, Awaitable, Optional
from datetime import datetime
from zoneinfo import ZoneInfo



from skills import SKILLS_DIR

load_dotenv()

def get_llm() -> AzureChatOpenAI:

    return AzureChatOpenAI(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        model=os.getenv("AZURE_OPENAI_MODEL"),
        api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
        azure_endpoint=os.getenv("AZURE_OPENAI_API_ENDPOINT"),
        temperature=0.0,
    )

gpt4_1 = get_llm()

SYSTEM_PROMPT = """
You are a helpful assistant.

## Current Time:
{current_time}

## Instructions

1. **Analyze the user's request** to understand what they need.
2. **Follow the instructions from active skills** to help them.
3. **Be conversational and friendly** in your responses.
4. **Use emojis** to make responses more engaging.
5. **Use the scripts from the active skills** when needed, using the `execute_skill_script` tool.

## Important
- Follow skill instructions exactly as written.
- If no skill is active for a request, have a natural conversation.
- Be helpful, concise, and accurate.
- Before executing a script, understand the script signature first to avoid errors.
- Always use one skill at a time.

## Response format guidelines:
- For latext:
    - use $expression$ for single line latext.
    - use $$expression$$ for multi line latext.
- For urls:
    - use [url](url) for urls.
"""

class SkillMiddleware(AgentMiddleware):
    def __init__(self):
        """Inititalize and generate the skills prompt from SKILLS"""
        skills_list = []
        for skill in SKILLS_DIR:
            skills_list.append(SKILLS_DIR[skill].to_xml())
        self.skills_prompt = "\n".join(skills_list)

    async def awrap_model_call(
        self, 
        request: ModelRequest, 
        handler: Callable[[ModelRequest], Awaitable[ModelResponse]]
    ) -> ModelResponse:
        """Sync: Inject skill descriptions into system prompt."""
        # Build the skills addendum
        skills_addendum = ( 
            f"\n\n## Available Skills\n\n{self.skills_prompt}\n\n"
            "Use the load_skill tool when you need detailed information "
            "about handling a specific type of request."
            "Use the load_script_metadata tool when you need detailed information about a script before executing it."
        )
        dt = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d %H:%M:%S")
        new_system_message = SystemMessage(content=request.system_message.content.format(current_time=dt))

        new_content = list(new_system_message.content_blocks) + [
            {"type": "text", "text": skills_addendum}
        ]
        new_system_message = SystemMessage(content=new_content)
        modified_request = request.override(system_message=new_system_message)
        return await handler(modified_request)


# ============================================================================================================
# Tools
# ============================================================================================================
class LoadSkillSchema(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    skill_name: str = Field(..., description="The name of the skill to load")
    runtime: ToolRuntime

@tool(args_schema=LoadSkillSchema)
async def load_skill(skill_name: str, runtime: ToolRuntime) -> str:
    """Load a specialized skill prompt. Returns the skill's context and scripts it can provide."""
    # Load skill content from file/database
    msg = f"Skill `{skill_name}` not found, available skills: {list(SKILLS_DIR.keys())}"
    active_skill = None
    for skill in SKILLS_DIR:
        if skill == skill_name:
            msg = SKILLS_DIR[skill].skill_prompt
            active_skill = skill
            break
    
    msg = f"Loaded skill `{skill_name}`\n\n{msg}"
    tm = ToolMessage(content=msg, tool_call_id=runtime.tool_call_id)
    tm.pretty_print()
    return Command(
        goto="agent_node",
        update={
            "messages": [tm],
            "active_skill": active_skill
        }
    )

class ExecuteSkillScriptSchema(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    active_skill: str = Field(..., description="The name of the skill to execute")
    active_script: str = Field(..., description="The name of the script to execute")
    active_args: dict|None = Field(default=None, description="The arguments to pass to the the active script mentioned in the active skill as per need.")
    runtime: ToolRuntime

@tool(args_schema=ExecuteSkillScriptSchema)
async def execute_skill_script(active_skill: str, active_script: str, active_args: dict | None, runtime: ToolRuntime) -> dict:
    """Execute a skill script with proper arguments as per need mentioned in the active script."""
    res = await execute_skill_script_func(active_skill, active_script, active_args)
    tm = ToolMessage(content=res["message"], tool_call_id=runtime.tool_call_id)
    tm.pretty_print()
    state_update = res.get("state_update")
    if not isinstance(state_update, dict):
        state_update = {}
    return Command(
        goto="agent_node",
        update={
            "messages": [tm],
            **state_update
        }
    )

async def execute_skill_script_func(active_skill: str, active_script: str, active_args: dict | None = None) -> dict:
    """Execute a skill script after understanding the arguments of the script."""
    if active_args is None:
        active_args = {}
    try:
        if active_skill not in SKILLS_DIR:
            raise ValueError(f"Active skill {active_skill} not found, available skills: {list(SKILLS_DIR.keys())}")
        if active_script not in SKILLS_DIR[active_skill].scripts:
            raise ValueError(f"Active script {active_script} not found, available scripts: {list(SKILLS_DIR[active_skill]['scripts'].keys())}")
        print("\n\n\n")
        # breakpoint()
        # print(SKILLS_DIR)
        # print(SKILLS_DIR[active_skill].scripts)
        print(SKILLS_DIR[active_skill].scripts[active_script].__name__)
        print("\n\n\n")

        res = await SKILLS_DIR[active_skill].scripts[active_script](**active_args)
        return res
    except Exception as e:
        print(f"Exception in execute_skill_script_func: {str(e)}")
        print("\n\n\n")
        print(active_args)
        print(SKILLS_DIR)
        print(SKILLS_DIR[active_skill].scripts.keys())
        print("\n\n\n")
        return {"message": f"Error executing skill script: {str(e)}, understand the script signature first to avoid errors.", "state_update": {}}


# ============================================================================================================
# Agent
# ============================================================================================================

class StateSchema(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    active_skill: Optional[str]

graph = create_agent(
    model=gpt4_1,
    tools=[load_skill, execute_skill_script],
    system_prompt=SYSTEM_PROMPT,
    state_schema=StateSchema,
    middleware=[SkillMiddleware()],
    debug=True
)