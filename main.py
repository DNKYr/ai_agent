import argparse
import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from functions.call_function import call_function
from functions.get_file_content import schema_get_file_content
from functions.get_files_info import schema_get_files_info
from functions.run_python_file import schema_run_python_file
from functions.write_file import schema_write_file
from prompt import system_prompt

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEYS")
if api_key == None:
    raise RuntimeError("Not found API Keys")

parser = argparse.ArgumentParser(description="Agent")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file,
    ]
)
client = genai.Client(api_key=api_key)
for _ in range(20):
    # Call Gemini API
    content = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions], system_instruction=system_prompt, temperature=0
        ),
    )

    if content.candidates:
        for candidate in content.candidates:
            if candidate.content:
                messages.append(candidate.content)

    if content.usage_metadata == None:
        raise RuntimeError("Empty content metadata")

    function_results = []
    if content.function_calls:
        for func in content.function_calls:
            function_call_result = call_function(func, args.verbose)

            if not function_call_result.parts:
                raise Exception("function_call_result has an empty Parts")

            if not function_call_result.parts[0].function_response:
                raise Exception("parts[0].from_function_response is None")

            if not function_call_result.parts[0].function_response.response:
                raise Exception("function return no result")

            function_results.append(function_call_result.parts[0])

            if args.verbose:
                print(
                    f"-> {function_call_result.parts[0].function_response.response['result']}"
                )

        messages.append(types.Content(role="user", parts=function_results))

        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {content.usage_metadata.candidates_token_count}")
    else:
        print(content.text)
        break

else:
    print("Maximum loop reached, program exit")
    exit(1)
