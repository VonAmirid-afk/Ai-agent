import os
import subprocess
from google.genai import types



schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a specified Python file relative to the working directory, with optional command-line arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of command-line arguments to pass to the Python file"
            ),
        },
        required=["file_path"],
    ),
)




def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(abs_path, os.path.dirname(file_path)))
        valid_target_directory = os.path.commonpath([abs_path, target_directory]) == abs_path

        if not valid_target_directory:
                return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(os.path.join(abs_path, file_path)):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", os.path.join(abs_path, file_path)]
        if args:
            command.extend(args)
        complete_process = subprocess.run(command, capture_output=True, text=True, cwd=abs_path, timeout=30)

        output = []
        if complete_process.returncode != 0:
            output.append(f"Process exited with code {complete_process.returncode}")
        if complete_process.stdout:
            output.append(f"STDOUT:\n{complete_process.stdout}")
        if complete_process.stderr:
            output.append(f"STDERR:\n{complete_process.stderr}")
        return "\n".join(output)
    except Exception as e:
        return f'Error: executing Python file:  {str(e)}'