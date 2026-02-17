import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute python files in a specific file path within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the executable python file, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Potential arguments for running python file (default value is None)",
                items=types.Schema(
                    type=types.Type.STRING, description="One argument for python file"
                ),
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(working_directory, file_path, args=None):
    working_directory_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_directory_abs, file_path))
    valid_file_in_dir = (
        os.path.commonpath([working_directory_abs, target_file])
        == working_directory_abs
    )
    if not valid_file_in_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'

    if file_path[-3:] != ".py":
        return f'Error: "{file_path}" is not a Python file'

    command = ["python", target_file]
    if args:
        command.extend(args)

    try:
        result = subprocess.run(command, text=True, timeout=30, capture_output=True)

        if result.returncode != 0:
            return f"Process exited with code {result.returncode}"

        if not result.stderr and not result.stdout:
            return "No output produced"

        return f"STDOUT: {result.stdout} \n STDERR: {result.stderr}"
    except Exception as e:
        return f"Error: {e}"
