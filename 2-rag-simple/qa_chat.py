import os
from openai import OpenAI
from dotenv import load_dotenv
from colorama import init, Fore, Style

# Initialize colorama for colored console output
init()

# Load environment variables from .env file
load_dotenv()

# Initialize OpenAI client
api_key = os.getenv('OPENAI_API_KEY')
if not api_key:
    print(f"{Fore.RED}Error: OPENAI_API_KEY not found in environment variables.{Style.RESET_ALL}")
    print("Please create a .env file with your OpenAI API key:")
    print("OPENAI_API_KEY=your-api-key-here")
    exit(1)

client = OpenAI(api_key=api_key)

def load_file_content(file_path):
    """Load and return the content of a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        print(f"{Fore.RED}Error: File '{file_path}' not found.{Style.RESET_ALL}")
        exit(1)
    except Exception as e:
        print(f"{Fore.RED}Error reading file: {e}{Style.RESET_ALL}")
        exit(1)

def get_answer(question, context):
    """Get answer from OpenAI based on the question and context."""
    try:
        system_prompt = f"""You are a helpful assistant that provides information about the FoldMaster 3000.
        
        Use the following documentation to answer questions. If the answer cannot be found in the documentation, 
        say 'I don't have enough information to answer that question.'
        
        Documentation:
        {context}"""
        
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": question}
            ],
            max_tokens=500,
            temperature=0.3
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"Error getting answer: {str(e)}"

def main():
    # Get the directory of the current script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(script_dir, 'fold_master_tutorial.md')
    
    print(f"{Fore.CYAN}Loading FoldMaster 3000 documentation...{Style.RESET_ALL}")
    context = load_file_content(file_path)
    
    print(f"\n{Fore.GREEN}Welcome to the FoldMaster 3000 Q&A Assistant!")
    print("Type 'exit' or 'quit' to end the session.")
    print("Ask me anything about the FoldMaster 3000!" + Style.RESET_ALL)
    
    while True:
        try:
            # Get user input
            user_input = input(f"\n{Fore.YELLOW}You: {Style.RESET_ALL}")
            
            # Check for exit command
            if user_input.lower() in ['exit', 'quit']:
                print(f"{Fore.CYAN}Goodbye!{Style.RESET_ALL}")
                break
                
            if not user_input.strip():
                continue
                
            # Get and display the answer
            print(f"\n{Fore.BLUE}Assistant: ", end='')
            answer = get_answer(user_input, context)
            print(f"{answer}{Style.RESET_ALL}")
            
        except KeyboardInterrupt:
            print(f"\n{Fore.CYAN}Goodbye!{Style.RESET_ALL}")
            break
        except Exception as e:
            print(f"\n{Fore.RED}An error occurred: {e}{Style.RESET_ALL}")

if __name__ == "__main__":
    main()
