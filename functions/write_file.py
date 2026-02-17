import os

from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="write or overwrite contents of a file given a specific file path within the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the written or overwritten python file, relative to the working directory",
            ),
            "content": types.Schema(
                type=types.Type.STRING, description="The new content in the file"
            ),
        },
        required=["file_path", "content"],
    ),
)


def write_file(working_directory, file_path, content):
    working_directory_abs = os.path.abspath(working_directory)
    target_file = os.path.normpath(os.path.join(working_directory_abs, file_path))
    valid_file_in_dir = (
        os.path.commonpath([working_directory_abs, target_file])
        == working_directory_abs
    )
    if not valid_file_in_dir:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    if os.path.isdir(target_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    parent_dire = os.path.dirname(file_path)
    if parent_dire:
        os.makedirs(parent_dire, exist_ok=True)

    try:
        with open(target_file, "w") as f:
            f.write(content)

        return (
            f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
        )
    except Exception as e:
        return f"Error: {e}"
