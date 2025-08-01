import os
from google.genai import types

def get_files_info(working_directory, directory="."):
    try:  
        full_path = os.path.join(working_directory, directory)
        working_dir_abs = os.path.abspath(working_directory)
        full_path_abs = os.path.abspath(full_path)

        if not full_path_abs.startswith(working_dir_abs):
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
        
        if not os.path.isdir(full_path):
            return f'Error: "{directory}" is not a directory'
        
        entries = os.listdir(full_path)
        result_lines = []

        for entry in entries:
            entry_path = os.path.join(full_path, entry)
            is_dir = os.path.isdir(entry_path)
            file_size =os.path.getsize(entry_path)
            line = f'- {entry}: file_size={file_size} bytes, is_dir={is_dir}'
            result_lines.append(line)

        return "\n".join(result_lines)

    except Exception as e:
        return f'Error: {str(e)}'
    

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)