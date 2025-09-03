from langchain_core.messages import HumanMessage #Langchain has a high level framework which allows us to build AI applications
from langchain_openai import ChatOpenAI #Langchain openai allows us to use openai
from langchain.tools import tool
from langgraph.prebuilt import create_react_agent #Langgraph is a complex framework which allows us to build AI agents
from dotenv import load_dotenv 
import requests

load_dotenv()

@tool
def calc(a:float, b: float) -> str:
    """Useful for performing basic calculations with floats"""
    print("Tool has been called.")
    return f"The sum of {a} and {b} is: {a+b}"
@tool
def get_time(location: str) -> str:
    """Return the current local time for a city using worldtimeapi.org.
    ALWAYS use this tool whenever the user asks for the time in any location."""
    # get timezone that contains the city's name
    timezone_list = requests.get("https://worldtimeapi.org/api/timezone",timeout = 10).json()
    lower = location.strip().lower().replace(" ","_")   
    match = [timezone for timezone in timezone_list if lower in timezone.lower()]    
    if not match:
        return f"Could not find timezone for'{location}'"  
    timezone = match[0]
    information = requests.get(f"https://worldtimeapi.org/api/timezone/{timezone}", timeout=10).json()
    date_time_str = information.get("datetime", "")
    read = date_time_str.replace("T", " ").split(".")[0]
    return f"{location} time ({timezone}): {read}"



    
    
def main():
    model = ChatOpenAI (temperature = 0)

    tools = [calc,get_time]
    agent_executor = create_react_agent(model,tools)

    print ("Welcome! I am your AI assistant. Type 'quit' to exit.")
    print ("You can ask me to perform calculations or chat with me.")

    while True:
        user_input = input("\nYou: ").strip()

        if user_input == 'quit':
            break
        print ("\nAssistant: ", end="")
        for chunk in agent_executor.stream(
            {"messages": [HumanMessage(content = user_input)]}
        ):
            if "agent" in chunk and "messages" in chunk["agent"]:
                for message in chunk["agent"]["messages"]:
                    print(message.content,end="")
        print()
if __name__ == "__main__":
    main()



