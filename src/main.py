import logging
from dotenv import load_dotenv
from config import AppConfig
from validators import validate_user_prompt
from ollama import Client,ChatResponse
from schema import function_to_schema 
from resilience import (
    AIApplicationError,
    APIConnectionTimeoutError,
    ProviderRateLimitError
)
# Configure logging style
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def execute_model_call(task: str) -> str:
    """Connects to the Ollama client infrastructure and handles streamed output loops."""
    try:
        # FIX: Changed Java style 'config.HOST' to Python class 'AppConfig.HOST'
        client = Client(
            host=AppConfig.HOST,
            headers={'Authorization': f'Bearer {AppConfig.API_KEY}'}
        )

        # FIX: Handled validation logic cleanly without Java-style parentheses
        if not task or task.isdigit():
            raise ValueError("Task cannot be blank or entirely composed of digits!")

        messages = [
            {
                'role': 'user',
                'content': f'Breakdown this task: {task} into goals',
            },
        ]
        
        full_response = ""
        
        # Stream evaluation block
        # FIX: Indented the entire block precisely to exactly 8 spaces inside the try-block
        for part in client.chat(AppConfig.MODEL_TAG, messages=messages, stream=True):
            content = part['message']['content']
            print(content, end='', flush=True)
            full_response += content
            
        print()
        return full_response

    except Exception as exc:
        if "timeout" in str(exc).lower():
            raise APIConnectionTimeoutError("AI Model response timed out.") from exc
        if "rate limit" in str(exc).lower() or "429" in str(exc):
            raise ProviderRateLimitError("Rate limit exceeded on provider endpoint.") from exc
        raise AIApplicationError(f"Unexpected provider dependency issue: {exc}") from exc

def get_temperature(city:str) -> str:
    """Get the current temperature of city
        Args:
         city: The name of the city
        Returns 
         the current temperature
    """
    temperatures ={
        "New York":"22",
        "London":"23",
        "Tokyo":"24"
    }
    return temperatures.get(city,"Unknown")


def get_tools_involved():
     client = Client(
            host=AppConfig.HOST,
            headers={'Authorization': f'Bearer {AppConfig.API_KEY}'}
        )
     messages = [{"role": "user", "content": "What is the temperature in New York?"}]
     response = client.chat(model=AppConfig.MODEL_TAG,messages=messages,tools=[get_temperature])
     messages.append(response.message)
     if response.message.tool_calls:
        call = response.message.tool_calls[0]
        result = get_temperature(**call.function.arguments)
        messages.append({"role": "tool", "tool_name": call.function.name, "content": str(result)})
        final_response = client.chat(model=AppConfig.MODEL_TAG,messages=messages,tools=[get_temperature])
        print(final_response.message.content)
        return final_response.message.content

def add(a:int,b:int)->int:
    """This functions take two integer arguments and gives their sum"""
    return a+b

def multiply(a:int,b:int)->int:
    """This functions take two arguments and multiply them and return the multiplied value"""
    return a*b

tool_dictionary={
    "add":add,
    "multiply":multiply
}

def sequential_tool_call():
    messages=[{"role":"user","content":"perform the specific operation (10+12)*10"}]
    client = Client(
            host=AppConfig.HOST,
            headers={'Authorization': f'Bearer {AppConfig.API_KEY}'}
        )
    counter=AppConfig.LOOP_COUNTER
    while counter >0 :
     counter-=1
     response:ChatResponse =client.chat(model=AppConfig.MODEL_TAG,messages=messages,
                                 tools=[function_to_schema(function) for function in tool_dictionary.values()],think=True)
     messages.append(response.message)
     print(f"Thinking:,{response.message.thinking}")
     print(f"Content:,{response.message.content}")
     if response.message.tool_calls:
      for tc in response.message.tool_calls:
          if tc.function.name in tool_dictionary:
              try:
                  result=tool_dictionary[tc.function.name](**tc.function.arguments)
              except (TypeError, ValueError) as e:
                  # wrong or missing arguments: tell the model so it can retry
                  result=f"Error calling '{tc.function.name}': {e}"
              print(f"Tool called,{tc.function.name}")
              print(f"Tool arguments,{tc.function.arguments}")
              print(f"result,{result}")
              messages.append({'role': 'tool', 'tool_name': tc.function.name, 'content': str(result)})
          else:
              messages.append({'role': 'tool', 'tool_name': tc.function.name,
                  'content': f"Tool '{tc.function.name}' does not exist. Available tools: {', '.join(tool_dictionary)}."})
     else:
         return response.message.content
     if counter == 0:
        raise AIApplicationError("Tool failed to fetch result within the Threshold",AppConfig.LOOP_COUNTER)
              
         
def get_prompt():
    """Application orchestration entry point managing user console interaction loops."""
    try:
        prompt = input("Enter the task you want to break down: ")
        print(prompt)

        # Run pre-execution constraints check
        task = validate_user_prompt(prompt)
        print(task)
        # Initiate secure streaming token transfer
        return execute_model_call(task)
        
    except ValueError as val_err:
        logging.warning(f"Validation failed: {val_err}")
    except AIApplicationError as app_err:
        logging.error(f"Application error caught: {app_err}")


if __name__ == "__main__":
    AppConfig.validate()
    choice=input("""Enter the number corresponding to the operation you want to perform 
                 1.Task Breakdown
                 2.Tool Call
                 3.Sequential Tool Call""").strip()
    match choice:
        case "1":
            print("This function will take task and break it down to goals")
            get_prompt()
        case "2":
            print("This function will execute a tool call")
            get_tools_involved()
        case "3":
            print("This function will execute a sequential tool call")
            sequential_tool_call()
        case _:
             print("Invalid choice! Please enter 1, 2, or 3.")    
    
