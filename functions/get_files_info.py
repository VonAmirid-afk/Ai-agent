import os
from google.genai import types





schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        abs_path = os.path.abspath(working_directory)
        target_directory = os.path.normpath(os.path.join(abs_path, directory))
        valid_target_directory = os.path.commonpath([abs_path, target_directory]) == abs_path
    
        if not valid_target_directory:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(target_directory):
            return f'Error: "{directory}" is not a directory'
        
        
        # return f'Success: "{directory}" is within the working directory'
        list_file = []
        for item in os.listdir(target_directory):
            try:
                name = item.split("/")[-1]
                file_size = os.path.getsize(os.path.join(target_directory, item))
                if os.path.isdir(os.path.join(target_directory, item)):
                    is_directory = True
                else:
                    is_directory = False
                list_file.append(f"- {name}: file_size={file_size} bytes, is_dir={is_directory}")
            except Exception as e:
                return f"Error: {str(e)}"
        return "\n".join(list_file)
    except Exception as e:
        return f"Error: {str(e)}"
    
    


    
    