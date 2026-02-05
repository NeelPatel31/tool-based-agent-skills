
import ast
import operator
from pydantic import BaseModel, Field

# Usually a markdown file with the name SKILL.md under the skill-name directory.
MATH_EXPERT_PROMPT = """---
name: math-expert
description: Use this skill to solve math easy to complex problems.
---

# Math Expert

Solve any kind of math easy to complex problem.

## When to use this skill

Use this skill when the user:
- asks about any math related problem
- requires that includes calculations and formulas
- requires that includes explanations and steps
- requires that includes examples and cases
- requires that includes applications and real-world examples
- requires that includes related topics and related information
- requires that includes related facts and information

## Instructions:

- Understand the user's question.
- Indentify the math problem that can answer the user's question.
- Solve the math problem.
- Return the information in a structured format.
- Follow the markdown format for the output, that includes table, list, bold, italic, latex as well as code blocks.
- Follow the script signature before executing the script.

## Scripts:
1.) evaluate_math_expression:
    When to use:
    - Evaluates math expressions(including nested expressions) (strings) using standard operators (+, -, *, /, //, %, **), constants (pi, e).
    - Evaluates functions (e.g., sqrt, sin, log, factorial) as in Python math.

    args:
        - expression(str): The mathematical expression to evaluate. (required)
    returns:
        - result(float): The numerical result of the evaluated math expression.
    raises:
        - error(str): The error message if the math expression is invalid (e.g., syntax error, unsupported function, etc.).

"""


class EvaluateMathExpressionSchema(BaseModel):
    expression: str = Field(..., description="The mathematical expression to evaluate.")


async def evaluate_math_expression(expression: str) -> dict:
    """
    When to use:
    - Evaluates math expressions(including nested expressions) (strings) using standard operators (+, -, *, /, //, %, **), constants (pi, e).
    - Evaluates functions (e.g., sqrt, sin, log, factorial) as in Python math.

    args:
        - expression(str): The mathematical expression to evaluate. Example: "sin(pi/4) + sqrt(2) * 3".
    returns:
        - result(float): The numerical result of the evaluated math expression.
    raises:
        - error(str): The error message if the math expression is invalid (e.g., syntax error, unsupported function, etc.).
    """
    # Supported operations
    import math

    # Supported operators and functions
    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos,
    }

    allowed_functions = {
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "asin": math.asin,
        "acos": math.acos,
        "atan": math.atan,
        "exp": math.exp,
        "log": math.log,
        "log10": math.log10,
        "log2": math.log2,
        "factorial": math.factorial,
        "pow": pow,
        "abs": abs,
        "ceil": math.ceil,
        "floor": math.floor,
        "round": round,
        "degrees": math.degrees,
        "radians": math.radians,
        "sinh": math.sinh,
        "cosh": math.cosh,
        "tanh": math.tanh,
        "pi": math.pi,
        "e": math.e
    }

    def _eval(node):
        if isinstance(node, ast.Constant):  # Numbers
            return node.value
        elif isinstance(node, ast.BinOp):  # Binary operations
            left = _eval(node.left)
            right = _eval(node.right)
            return operators[type(node.op)](left, right)
        elif isinstance(node, ast.UnaryOp):  # Unary operations
            operand = _eval(node.operand)
            return operators[type(node.op)](operand)
        elif isinstance(node, ast.Call):  # Function calls (e.g., sin(x))
            if isinstance(node.func, ast.Name) and node.func.id in allowed_functions:
                func = allowed_functions[node.func.id]
                args = [_eval(arg) for arg in node.args]
                return func(*args)
            else:
                raise ValueError(f"Unsupported function: {ast.dump(node)}")
        elif isinstance(node, ast.Name):
            # Allow math constants pi, e, etc.
            if node.id in allowed_functions:
                return allowed_functions[node.id]
            raise ValueError(f"Unknown identifier: {node.id}")
        else:
            raise ValueError(f"Unsupported operation: {type(node)}")

    try:
        # Parse the expression into an AST
        tree = ast.parse(expression, mode='eval')
        outcome = _eval(tree.body)

        message = f"The result of the expression {expression} is {outcome}"
        data = {
            "message": message,
            "state_update": {
                "math_result": outcome
            }
        }
        return data
        
    except SyntaxError as e:
        print(f"Exception in evaluate_math_expression: {str(e)}")
        message = f"Invalid mathematical expression: {expression}"
        data = {
            "message": message,
            "state_update": {}
        }
        return data

    except Exception as e:
        print(f"Exception in evaluate_math_expression: {str(e)}")
        message = f"Error evaluating mathematical expression: {expression}"
        data = {
            "message": message,
            "state_update": {}
        }
        return data