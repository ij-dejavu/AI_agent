import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    try:  
        full_path = os.path.join(working_directory, file_path)
        working_dir_abs = os.path.abspath(working_directory)
        full_path_abs = os.path.abspath(full_path)

        if not full_path_abs.startswith(working_dir_abs):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(full_path):
            return f'Error: File "{file_path}" not found.'
        
        if not full_path.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file.'
        
        completed_process = subprocess.run(["python", file_path] + args, timeout=30, cwd=working_directory, capture_output=True, text=True)

        if not completed_process.stdout and not completed_process.stderr:
            return "No output produced."
        
        output = f'STDOUT:\n{completed_process.stdout}\nSTDERR:\n{completed_process.stderr}'

        if completed_process.returncode != 0:
            output += f'\nProcess exited with code {completed_process.returncode}'

        return output

    except Exception as e:
        return f'Error: executing Python file: {e}'
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute Python files with optional arguments.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The path to the file, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)