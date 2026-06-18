import os
from google.genai import types
from functions import call_functions


schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a specified file relative to the working directory, creating directories if necessary",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to write to, relative to the working directory"
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to write to the file"
            ),
        },
        required=["file_path", "content"],
    ),
)


def write_file(working_directory: str, file_path: str, content: str) -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(abs_path, os.path.dirname(file_path)))
        valid_target_directory = os.path.commonpath([abs_path, target_directory]) == abs_path

        if not valid_target_directory:
                return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'
            
        if not os.path.isdir(target_directory):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        os.makedirs(os.path.dirname(os.path.join(target_directory, file_path)), exist_ok=True)
        with open(os.path.join(target_directory, file_path), 'w') as f:
            f.write(content)
            return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: {str(e)}'

