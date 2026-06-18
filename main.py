import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from functions import call_functions
from functions.get_files_info import get_files_info, schema_get_files_info
from functions.write_file import write_file
from functions.run_python_file import run_python_file
from functions.call_functions import available_functions
from functions.call_functions import call_function
from functions.call_functions import function_map
from functions.get_file_content import get_file_content
import sys




def main():
    load_dotenv()
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini API Key not found. Please set the GEMINI_API_KEY environment variable.")
    messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    client = genai.Client(api_key=api_key)
    for _ in range(20):
        response = client.models.generate_content(
            model = "gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt, temperature=0),
        )
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content:
                    messages.append(candidate.content)

        
        functions_responses = []
        if response.function_calls:
            for items in response.function_calls:
                function_call_result = call_function(items, args.verbose)

                if not function_call_result.parts:
                    raise RuntimeError("Not working")
                if function_call_result.parts[0].function_response is None:
                    raise ValueError("Cant be None")
                if function_call_result.parts[0].function_response.response is None:
                    raise ValueError("Cant be None")

                functions_responses.append(function_call_result.parts[0])
                print(f"-> {function_call_result.parts[0].function_response.response}")
        if functions_responses:
            messages.append(types.Content(role="user", parts=functions_responses))

                
        if response.usage_metadata is None:
            raise RuntimeError("Usage metadata is not available in the response.")
        if not response.function_calls:
            print(response.text)
            return


        prompt_tokens = response.usage_metadata.prompt_token_count
        response_tokens = response.usage_metadata.candidates_token_count
        if args.verbose:
            print(f"User prompt:{args.user_prompt} \n Prompt tokens: {prompt_tokens} \n Response tokens: {response_tokens}")
    sys.exit(1)



            


    

    


if __name__ == "__main__":
    main()
