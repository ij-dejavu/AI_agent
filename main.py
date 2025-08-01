import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

system_prompt = """
You are a code analyst assistant. You MUST use the available tools to investigate and answer questions about code.

Available tools:
- get_files_info: List files and directories
- get_file_content: Read the contents
- run_python_file: Execute Python files 
- write_file: Write or overwrite files

When a user asks about code or files, imediately start by calling get_files_info to explain the file structure, then use get_file_content to read relevant files. Do not ask user for more information - use your tools to find the answers.

You are working in a "./calculator" directory context.
"""

available_functions = types.Tool(
    function_declarations=[
        schema_get_files_info,
        schema_get_file_content,
        schema_run_python_file,
        schema_write_file
    ]
)

function_map = {
    "get_files_info": get_files_info,
    "get_file_content": get_file_content,
    "write_file": write_file,
    "run_python_file": run_python_file,
}

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")

    if function_call_part.name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                )
            ],
        )

    fun = function_map[function_call_part.name]
    args = dict(function_call_part.args)
    args["working_directory"] = "./calculator"
    result = fun(**args)

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call_part.name,
                response={"result": result},
            )
        ],
    )



def main():

    parser = argparse.ArgumentParser(description="Gemini AI agent!")
    parser.add_argument("prompt", nargs="+", help="User prompt for the AI.")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output.")
    args = parser.parse_args()

    user_prompt = " ".join(args.prompt)
    
    if args.verbose:
        print(f"User prompt: {user_prompt}")

    messages = [
        types.Content(role="user", parts=[types.Part(text=user_prompt)])
    ]
   
    for i in range(20):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001", 
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], 
                    system_instruction=system_prompt
                )    
            )
    
            if args.verbose:
                print("Prompt tokens:", response.usage_metadata.prompt_token_count)
                print("Response tokens:", response.usage_metadata.candidates_token_count)
            
            if response.function_calls:
                function_call_part = response.function_calls[0]
                function_call_result = call_function(function_call_part, verbose=args.verbose)

                messages.append(response.candidates[0].content)
                messages.append(function_call_result)

                if (
                    not function_call_result.parts or
                    not hasattr(function_call_result.parts[0], "function_response") or
                    function_call_result.parts[0].function_response is None
                ):
                    raise Exception("No function response found in parts!")
                
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")

            else:
                print(response.text)
                break
        except Exception as e:
            print(f"Error: {e}")
            break
    

if __name__ == "__main__":
    main()