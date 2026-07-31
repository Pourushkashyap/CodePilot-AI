from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import TypedDict, Annotated, Optional
from pydantic import BaseModel,Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import ChatMessage, BaseMessage,AIMessage,SystemMessage
import traceback
from datetime import datetime, UTC
import os
from pathlib import Path
import ast
import shutil
import subprocess
import tempfile
from pathlib import Path
import time
import re

load_dotenv()

llm = ChatGoogleGenerativeAI(model='gemini-2.5-flash')


class ErrorReport(TypedDict):
    error_type: str
    message: str
    stack_trace: str
    file_path: str
    line_number: int
    function_name: str
    timestamp: str
    source: str
    
class SourceContext(TypedDict):
    file_path: str

    function_name: str
    class_name: str | None

    start_line: int
    end_line: int

    code: str

    arguments: list[str]
    local_variables: list[str]
    called_functions: list[str]
    imports: list[str]    
    
class DiagnosisReport(TypedDict):
    summary: str
    root_cause: str
    confidence: float
    reasoning: str
    
class RetrievedFunction(TypedDict):

    function_name: str

    file_path: str

    code: str
    


class Patch(BaseModel):

    summary: str = Field(
        description="Short summary of the proposed fix."
    )

    explanation: str = Field(
        description="Why this fix will solve the problem."
    )

    modified_function: str = Field(
        description="Complete updated source code of ONLY the modified function. "
        "MUST be valid, properly formatted, multi-line Python code with real "
        "newline characters and correct indentation — exactly as it would appear "
        "in a .py file. Do NOT collapse the function onto a single line."
    )

    confidence: float = Field(
        description="Confidence between 0 and 1."
    )
    
    
class PatchValidation(TypedDict):

    valid: bool

    reason: str

    errors: list[str]
    
class TestResult(TypedDict):
    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    execution_time: float
    sandbox_path: str
    


class RegressionResult(TypedDict):
    passed: bool
    total_tests: int
    passed_tests: int
    failed_tests: int
    failed_test_names: list[str]
    stdout: str
    stderr: str
    
    
class RegressionAnalysis(BaseModel):

    summary: str = Field(
        description="Summary of regression test results."
    )

    decision: str = Field(
        description="PASS, RETRY, or FAIL."
    )

    reasoning: str = Field(
        description="Why this decision was made."
    )

    confidence: float = Field(
        description="Confidence between 0 and 1."
    )
    
class DebugState(TypedDict):

    project_path: str

    entry_file: str

    error: ErrorReport | None

    source_context: SourceContext | None

    diagnosis: DiagnosisReport | None

    retrieved_context: list[RetrievedFunction]

    proposed_patch: Patch | None

    validation: PatchValidation | None

    test_result: TestResult | None

    regression_result: RegressionResult | None

    regression_analysis: RegressionAnalysis | None

    status: str
    
    stdout: str

    stderr: str

    exit_code: int
    
    retry_count: int
    risk_level:str | None
    
    

ANSI_ESCAPE = re.compile(r'\x1B\[[0-?]*[ -/]*[@-~]')

def remove_ansi(text: str) -> str:
    return ANSI_ESCAPE.sub("", text)

    

def detect_error(state: DebugState):

    stderr = remove_ansi(state["stderr"])

    if not stderr.strip():
        return {
            "status": "success"
        }

    
    last_line = stderr.strip().splitlines()[-1]

    if ":" in last_line:
        error_type, message = last_line.split(":", 1)
        error_type = error_type.strip()
        message = message.strip()
    else:
        error_type = "UnknownError"
        message = last_line

    
    matches = re.findall(
      r'File "(.+?)", line (\d+), in (.+)',
      stderr
    )

    if matches:
        file_path, line_number, function_name = matches[-1]
    else:
        file_path = state["entry_file"]
        line_number = 0
        function_name = "<module>"

    error = ErrorReport(
        error_type=error_type,
        message=message,
        stack_trace=stderr,
        file_path=file_path,
        line_number=int(line_number),
        function_name=function_name,
        timestamp=datetime.now(UTC).isoformat(),
        source="runtime"
    )

    return {
        "error": error,
        "status": "error_detected"
    }     
            
        
def run_project(state):

    result = subprocess.run(
        ["python", state["entry_file"]],
        cwd=state["project_path"],
        capture_output=True,
        text=True
    )

    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.returncode,
        "status": "failed" if result.returncode != 0 else "success"
    }

def parse_python_file(file_path: str) ->tuple[ast.Module, list[str]]:
    """ 
    Parse a Python source file into an AST and return
    both the AST and the source lines.
    """
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist.")
    with path.open('r',encoding='utf-8') as f:
        source = f.read()
    tree = ast.parse(source)
    
    return tree, source.splitlines()    


def find_function(
    tree: ast.Module,
    error_line: int
) -> ast.FunctionDef | None:

    for node in ast.walk(tree):

        if isinstance(node, ast.FunctionDef):

            if node.lineno <= error_line <= node.end_lineno:

                return node

    return None





def extract_function_code(
    function: ast.FunctionDef,
    source_lines: list[str]
) -> tuple[str, int, int]:
    """
    Extract the complete source code of a function.

    Returns:
        code
        start_line
        end_line
    """

    start = function.lineno
    end = function.end_lineno

    code = "\n".join(source_lines[start - 1:end])

    return code, start, end






def find_called_functions(function: ast.FunctionDef) -> list[str]:
    """
    Return all function names called inside a function.
    """

    called_functions = []

    for node in ast.walk(function):

        if isinstance(node, ast.Call):

            # foo()
            if isinstance(node.func, ast.Name):
                called_functions.append(node.func.id)

            # obj.foo()
            elif isinstance(node.func, ast.Attribute):
                called_functions.append(node.func.attr)

    return list(set(called_functions))




def extract_source_context(
    error: ErrorReport
) -> SourceContext:

    tree, lines = parse_python_file(
        error["file_path"]
    )

    function = find_function(
        tree,
        error["line_number"]
    )

    if function is None:
        raise ValueError(
            "Unable to locate function containing the error."
        )

    code, start, end = extract_function_code(
        function,
        lines
    )

    return SourceContext(
    file_path=error["file_path"],
    function_name=function.name,
    class_name=None,
    start_line=start,
    end_line=end,
    code=code,
    arguments=[a.arg for a in function.args.args],
    local_variables=[],
    called_functions=find_called_functions(function),
    imports=[]
)
    
    
    
def source_context_agent(state: DebugState):

    context = extract_source_context(
        state["error"]
    )

    return {
        "source_context": context
    }
    


class Diagnosis(BaseModel):

    summary: str = Field(
        description="Short summary of the error."
    )

    root_cause: str = Field(
        description="Actual reason behind the error."
    )

    reasoning: str = Field(
        description="Step-by-step reasoning."
    )

    confidence: float = Field(
        description="Confidence between 0 and 1."
    )
    
structured_llm = llm.with_structured_output(Diagnosis)




def diagnosis_agent(state: DebugState):

    error = state["error"]
    context = state["source_context"]

    prompt = f"""
You are an expert Python debugging assistant.

Analyze the runtime error.

ERROR TYPE:
{error["error_type"]}

MESSAGE:
{error["message"]}

FILE:
{error["file_path"]}

FUNCTION:
{context["function_name"]}

SOURCE CODE:

{context["code"]}

Your tasks:

1. Explain what caused this error.
2. Explain why it happened.
3. Mention the exact failing statement.
4. Do NOT generate a fix.
5. Return structured output.
"""

    response = structured_llm.invoke(
        [HumanMessage(content=prompt)]
    )

    diagnosis = DiagnosisReport(
        summary=response.summary,
        root_cause=response.root_cause,
        reasoning=response.reasoning,
        confidence=response.confidence
    )

    return {
        "diagnosis": diagnosis
    }
    


def find_called_functions(function: ast.FunctionDef) -> list[str]:
    """
    Return all function names called inside a function.
    """

    called_functions = []

    for node in ast.walk(function):

        if isinstance(node, ast.Call):

            # foo()
            if isinstance(node.func, ast.Name):
                called_functions.append(node.func.id)

            # obj.foo()
            elif isinstance(node.func, ast.Attribute):
                called_functions.append(node.func.attr)

    return list(set(called_functions))






def find_function_in_project(
    project_path: str,
    function_name: str
) -> tuple[str, ast.FunctionDef] | None:
    """
    Search every Python file in the project for a function definition.
    """

    project = Path(project_path)

    for py_file in project.rglob("*.py"):

        try:

            tree, _ = parse_python_file(str(py_file))

            for node in ast.walk(tree):

                if isinstance(node, ast.FunctionDef):

                    if node.name == function_name:

                        return str(py_file), node

        except Exception:
            continue

    return None


def retrieve_function(
    project_path: str,
    function_name: str
) -> RetrievedFunction | None:

    result = find_function_in_project(
        project_path,
        function_name
    )

    if result is None:
        return None

    file_path, function = result

    _, lines = parse_python_file(file_path)

    code, _, _ = extract_function_code(
        function,
        lines
    )

    return RetrievedFunction(
        function_name=function_name,
        file_path=file_path,
        code=code
    )
    
    
def ast_retriever(state: DebugState):

    if state["source_context"] is None:
        return {
            "retrieved_context": []
        }

    max_depth = 3

    retrieved: list[RetrievedFunction] = []

    visited: set[str] = set()

    def dfs(function_name: str, depth: int):

        if depth > max_depth:
            return

        if function_name in visited:
            return

        visited.add(function_name)

        result = retrieve_function(
            state["project_path"],
            function_name
        )

        if result is None:
            return

        retrieved.append(result)

        tree, _ = parse_python_file(
            result["file_path"]
        )

        function = None

        for node in ast.walk(tree):

            if (
                isinstance(node, ast.FunctionDef)
                and node.name == function_name
            ):
                function = node
                break

        if function is None:
            return

        for called in find_called_functions(function):
            dfs(called, depth + 1)

    dfs(
        state["source_context"]["function_name"],
        0
    )

    return {
        "retrieved_context": retrieved
    }
    
    
structured_patch_llm = llm.with_structured_output(Patch)

def build_context(retrieved_context):

    context = ""

    for func in retrieved_context:

        context += f"""
Function Name:
{func["function_name"]}

Code:

{func["code"]}

----------------------------------------
"""

    return context


def patch_generator_agent(state: DebugState):

    error = state["error"]
    source_context = state["source_context"]
    diagnosis = state["diagnosis"]
    retrieved_context = state["retrieved_context"]

    related_code = build_context(retrieved_context)

    prompt = f"""
You are a Senior Python Software Engineer.

Your task is to fix a runtime bug.

Error Type:
{error["error_type"]}

Message:
{error["message"]}

Root Cause:
{diagnosis["root_cause"]}

Reasoning:
{diagnosis["reasoning"]}

Stack Trace:

{error["stack_trace"]}

Current Function:

{source_context["code"]}

Related Functions:

{related_code}

File:

{error["file_path"]}

Error Line:

{error["line_number"]}

Diagnosis Confidence:

{diagnosis["confidence"]}

Rules:

1. Modify ONLY the failing function.
2. Preserve the function name exactly.
3. Preserve the parameters exactly.
4. Preserve the return type if one exists.
5. Do not modify helper functions.
6. Do not invent new APIs.
7. Do not remove existing logic unless necessary.
8. Return the COMPLETE updated function.
9. The returned code must be valid Python syntax.
10. Do not return markdown or triple backticks.
11. Preserve the original behavior of the function as much as possible.
12. Do NOT delete existing statements unless they are the direct cause of the bug.
13. Prefer modifying existing code instead of removing it.
14. If replacing a statement, explain why.
"""

    patch = structured_patch_llm.invoke(
    [HumanMessage(content=prompt)]
    )

    return {
        "proposed_patch": patch,
        "retry_count": state.get("retry_count", 0) + 1
    }
    
    


def validate_patch(
    original_code: str,
    patch: Patch
) -> PatchValidation:

    errors = []

    
    try:
        new_tree = ast.parse(
            patch.modified_function
        )

    except SyntaxError as e:

        return PatchValidation(
            valid=False,
            reason="Syntax Error",
            errors=[str(e)]
        )

    
    try:
        original_tree = ast.parse(
            original_code
        )

    except Exception as e:

        return PatchValidation(
            valid=False,
            reason="Unable to parse original code",
            errors=[str(e)]
        )

    
    if (
        len(original_tree.body) == 0
        or
        not isinstance(original_tree.body[0], ast.FunctionDef)
    ):
        return PatchValidation(
            valid=False,
            reason="Original code is not a function",
            errors=["Original function missing"]
        )

    if (
        len(new_tree.body) == 0
        or
        not isinstance(new_tree.body[0], ast.FunctionDef)
    ):
        return PatchValidation(
            valid=False,
            reason="Generated code is not a function",
            errors=["Generated function missing"]
        )

    original_function = original_tree.body[0]
    new_function = new_tree.body[0]

    
    if original_function.name != new_function.name:

        errors.append(
            "Function name has been changed."
        )

    
    if len(original_function.args.args) != len(new_function.args.args):

        errors.append(
            "Function parameter count has changed."
        )

    else:

        for old_arg, new_arg in zip(
            original_function.args.args,
            new_function.args.args
        ):

            if old_arg.arg != new_arg.arg:

                errors.append(
                    f"Parameter '{old_arg.arg}' renamed to '{new_arg.arg}'."
                )

    
    dangerous_functions = {
        "eval",
        "exec",
        "compile",
        "open",
        "__import__"
    }

    dangerous_attributes = {
        "system",
        "popen",
        "remove",
        "unlink",
        "rmdir",
        "removedirs",
        "rmtree"
    }

    dangerous_modules = {"os", "shutil", "subprocess", "sys"}

    for node in ast.walk(new_tree):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name):
                if node.func.id in dangerous_functions:
                   errors.append(f"Dangerous function used: {node.func.id}")
            elif isinstance(node.func, ast.Attribute):
                 if (
                    isinstance(node.func.value, ast.Name)
                    and node.func.value.id in dangerous_modules
                    and node.func.attr in dangerous_attributes
            ):
                   errors.append(
                    f"Dangerous API used: {node.func.value.id}.{node.func.attr}"
                )

    
    if len(new_function.body) == 1:

        stmt = new_function.body[0]

        if isinstance(stmt, ast.Pass):

            errors.append(
                "Generated function contains only 'pass'."
            )

   
    if errors:

        return PatchValidation(
            valid=False,
            reason="Patch validation failed.",
            errors=errors
        )

    return PatchValidation(
        valid=True,
        reason="Patch validation successful.",
        errors=[]
    )        
                        
def validation_agent(state: DebugState):

    if state["source_context"] is None:
        return {
            "validation": PatchValidation(
                valid=False,
                reason="Source context missing.",
                errors=["source_context is None"]
            )
        }

    if state["proposed_patch"] is None:
        return {
            "validation": PatchValidation(
                valid=False,
                reason="Patch missing.",
                errors=["proposed_patch is None"]
            )
        }

    validation = validate_patch(
        original_code=state["source_context"]["code"],
        patch=state["proposed_patch"]
    )

    return {
        "validation": validation
    }
    
    


def replace_function(
    source_code: str,
    new_function_code: str
) -> str:
    """
    Replace an existing function in the source file with the
    newly generated function.

    Parameters
    ----------
    source_code : str
        Complete source code of the file.

    new_function_code : str
        Complete updated function generated by the LLM.

    Returns
    -------
    str
        Updated source code.
    """

    
    source_tree = ast.parse(source_code)

    
    new_tree = ast.parse(new_function_code)

    if (
        len(new_tree.body) == 0
        or
        not isinstance(new_tree.body[0], ast.FunctionDef)
    ):
        raise ValueError(
            "Generated patch does not contain a valid function."
        )

    new_function = new_tree.body[0]

    class FunctionReplacer(ast.NodeTransformer):

        def visit_FunctionDef(self, node):

            if node.name == new_function.name:
                return new_function

            return node

    updated_tree = FunctionReplacer().visit(source_tree)

    ast.fix_missing_locations(updated_tree)

    return ast.unparse(updated_tree)        



def risk_classifier_agent(state: DebugState):
    sensitive_keywords = {"auth", "payment", "login", "password", "token", "security"}
    file_path = state["source_context"]["file_path"].lower()
    risk = "high" if any(k in file_path for k in sensitive_keywords) else "low"
    return {"risk_level": risk}


def sandbox_test_agent(state: DebugState):

    project_path = state["project_path"]
    source_context = state["source_context"]
    patch = state["proposed_patch"]

    temp_dir = tempfile.mkdtemp()
    project_root = Path(project_path)
    sandbox_project = Path(temp_dir) / project_root.name

    shutil.copytree(project_root, sandbox_project)

    relative_path = Path(source_context["file_path"]).relative_to(project_root)
    sandbox_file = sandbox_project / relative_path

    with open(sandbox_file, "r", encoding="utf-8") as f:
        source = f.read()

    updated_source = replace_function(source, patch.modified_function)

    with open(sandbox_file, "w", encoding="utf-8") as f:
        f.write(updated_source)

    
    start_time = time.perf_counter()

    try:
        result = subprocess.run(
            ["python", state["entry_file"]],
            cwd=sandbox_project,
            capture_output=True,
            text=True,
            timeout=10
        )

        end_time = time.perf_counter()

        return {
            "test_result": TestResult(
                passed=result.returncode == 0,
                exit_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                execution_time=end_time - start_time,
                sandbox_path=str(sandbox_project)
            )
        }

    except subprocess.TimeoutExpired:
        end_time = time.perf_counter()

        return {
            "test_result": TestResult(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr="Execution timed out — possible infinite loop introduced by patch.",
                execution_time=end_time - start_time,
                sandbox_path=str(sandbox_project)
            )
        }
        
        
def regression_test_agent(state: DebugState):

    if state["test_result"] is None:
        return {
            "regression_result": RegressionResult(
                passed=False,
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                failed_test_names=[],
                stdout="",
                stderr="Sandbox test result not found."
            )
        }

    
    if not state["test_result"]["passed"]:
        return {
            "regression_result": RegressionResult(
                passed=False,
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                failed_test_names=[],
                stdout="",
                stderr="Skipped — sandbox execution failed."
            )
        }

    sandbox_path = state["test_result"]["sandbox_path"]

    try:
        result = subprocess.run(
            ["pytest"],
            cwd=sandbox_path,
            capture_output=True,
            text=True,
            timeout=60
        )
    except subprocess.TimeoutExpired:
        return {
            "regression_result": RegressionResult(
                passed=False,
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                failed_test_names=[],
                stdout="",
                stderr="Regression suite timed out."
            )
        }

    stdout = result.stdout
    stderr = result.stderr

    
    if result.returncode == 5:
        return {
            "regression_result": RegressionResult(
                passed=True,   
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                failed_test_names=[],
                stdout=stdout,
                stderr="No test suite found — regression check skipped."
            )
        }

    passed_tests = 0
    failed_tests = 0

    passed_match = re.search(r"(\d+)\s+passed", stdout)
    failed_match = re.search(r"(\d+)\s+failed", stdout)

    if passed_match:
        passed_tests = int(passed_match.group(1))
    if failed_match:
        failed_tests = int(failed_match.group(1))

    failed_test_names = [
        line.split()[1]
        for line in stdout.splitlines()
        if line.startswith("FAILED ")
    ]

    return {
        "regression_result": RegressionResult(
            passed=result.returncode == 0,
            total_tests=passed_tests + failed_tests,
            passed_tests=passed_tests,
            failed_tests=failed_tests,
            failed_test_names=failed_test_names,
            stdout=stdout,
            stderr=stderr
        )
    }                        

    


class RegressionAnalysis(BaseModel):

    summary: str = Field(
        description="Summary of regression test results."
    )

    decision: str = Field(
        description="PASS, RETRY, or FAIL."
    )

    reasoning: str = Field(
        description="Why this decision was made."
    )

    confidence: float = Field(
        description="Confidence between 0 and 1."
    )    
    
structured_regression_llm = llm.with_structured_output(
    RegressionAnalysis
)

from langchain_core.messages import HumanMessage

def regression_analysis_agent(state: DebugState):

    error = state["error"]
    diagnosis = state["diagnosis"]
    patch = state["proposed_patch"]
    validation = state["validation"]
    test_result = state["test_result"]
    regression_result = state["regression_result"]

    prompt = f"""
You are a Senior Software Engineer.

A proposed bug fix has completed testing.

Original Error:

{error}

Diagnosis:

{diagnosis}

Generated Patch:

{patch.modified_function}

Patch Validation:

{validation}

Sandbox Result:

{test_result}

Sandbox Exit Code:

{test_result["exit_code"]}

Sandbox Passed:

{test_result["passed"]}

Regression Test Result:

{regression_result}

Your task:

You are evaluating whether the generated patch truly fixed the program.

Important Rules:

1. A patch is PASS only if the sandbox execution completed successfully.

2. If the patched program still terminates with any exception, the decision MUST NOT be PASS.

3. Replacing one runtime exception with another runtime exception is NOT considered a successful fix.

4. If the patch still causes a non-zero exit code, return RETRY.

5. Consider regression tests only after successful sandbox execution.

Decision Rules:

PASS:
- Sandbox execution succeeded.
- exit_code == 0
- No runtime exception.
- Regression tests passed.

RETRY:
- Sandbox execution failed.
- exit_code != 0
- Another exception is raised.
- Validation succeeded but patch still crashes.

FAIL:
- Unsafe patch.
- Validation failed.
- Multiple retry attempts exhausted.
"""

    response = structured_regression_llm.invoke(
        [HumanMessage(content=prompt)]
    )

    return {
        "status": response.decision,
        "regression_analysis": response
    }
    
from langgraph.types import interrupt

def human_approval_agent(state: DebugState):
    decision = interrupt({
        "message": "This patch touches a high-risk file. Approve before applying?",
        "file_path": state["source_context"]["file_path"],
        "patch_summary": state["proposed_patch"].summary,
        "diff": state["proposed_patch"].modified_function
    })

    if decision == "approve":
        return {"status": "approved"}
    else:
        return {"status": "rejected"}
    
    
    
def backup_file(file_path: str) -> str:
    backup_path = file_path + ".bak"
    shutil.copy(file_path, backup_path)
    return backup_path


def apply_patch_agent(state: DebugState):
    file_path = state["source_context"]["file_path"]

    backup_file(file_path)   # NEW — safety net before overwriting

    with open(file_path, "r", encoding="utf-8") as f:
        source = f.read()

    updated = replace_function(source, state["proposed_patch"].modified_function)

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(updated)

    return {"status": "applied"}



from langgraph.types import interrupt

def human_approval_agent(state: DebugState):
    decision = interrupt({
        "message": "This patch touches a high-risk file. Approve before applying?",
        "file_path": state["source_context"]["file_path"],
        "patch_summary": state["proposed_patch"].summary,
        "diff": state["proposed_patch"].modified_function
    })

    if decision == "approve":
        return {"status": "approved"}
    else:
        return {"status": "rejected"}
    
    
def validation_router(state: DebugState):

    if state.get("retry_count", 0) >= 3:
        return "patch_generator"  

    validation = state["validation"]

    if validation["valid"]:
        return "sandbox"

    return "patch_generator"


def regression_router(state):

    if state.get("retry_count", 0) >= 3:
        return "fail"

    validation = state["validation"]

    if not validation["valid"]:
        return "retry"

    test = state["test_result"]

    if not test["passed"]:
        return "retry"

    regression = state["regression_result"]

    if not regression["passed"]:
        return "retry"

    return "pass"


def risk_router(state: DebugState):
    if state["risk_level"] == "high":
        return "human_approval"
    return "apply_patch"


def approval_router(state: DebugState):
    if state["status"] == "approved":
        return "apply_patch"
    return "end"


def run_project_router(state: DebugState):

    if state["status"] == "success":
        return "end"

    return "detect_error"




builder = StateGraph(DebugState)



builder.add_node("run_project", run_project)

builder.add_node("detect_error", detect_error)

builder.add_node("source_context", source_context_agent)

builder.add_node("diagnosis", diagnosis_agent)

builder.add_node("retriever", ast_retriever)

builder.add_node("patch_generator", patch_generator_agent)

builder.add_node("validation", validation_agent)

builder.add_node("sandbox_test", sandbox_test_agent)

builder.add_node("regression_test", regression_test_agent)

builder.add_node("regression_analysis", regression_analysis_agent)

builder.add_node("risk_classifier", risk_classifier_agent)
builder.add_node("human_approval", human_approval_agent)
builder.add_node("apply_patch", apply_patch_agent)



builder.add_edge(
    START,
    "run_project"
)



builder.add_conditional_edges(
    "run_project",
    run_project_router,
    {
        "detect_error": "detect_error",
        "end": END,
    },
)



builder.add_edge(
    "detect_error",
    "source_context"
)

builder.add_edge(
    "source_context",
    "diagnosis"
)

builder.add_edge(
    "diagnosis",
    "retriever"
)

builder.add_edge(
    "retriever",
    "patch_generator"
)

builder.add_edge(
    "patch_generator",
    "validation"
)



builder.add_conditional_edges(
    "validation",
    validation_router,
    {
        "sandbox": "sandbox_test",
        "patch_generator": "patch_generator",
    },
)



builder.add_edge(
    "sandbox_test",
    "regression_test"
)

builder.add_edge(
    "regression_test",
    "regression_analysis"
)





builder.add_conditional_edges(
    "regression_analysis",
    regression_router,
    {
        "pass": "risk_classifier",   
        "retry": "patch_generator",
        "fail": END,
    },
)

builder.add_conditional_edges(
    "risk_classifier",
    risk_router,
    {
        "human_approval": "human_approval",
        "apply_patch": "apply_patch",
    },
)

builder.add_conditional_edges(
    "human_approval",
    approval_router,
    {
        "apply_patch": "apply_patch",
        "end": END,
    },
)



memory = MemorySaver()

graph = builder.compile(
    checkpointer=memory
)                


