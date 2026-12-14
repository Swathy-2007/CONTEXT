print("GROQ CHATBOT STARTED")
import os
import sys
import subprocess

# Install missing packages automatically
try:
    from groq import Groq
    from dotenv import load_dotenv

except ImportError:
    subprocess.check_call([
        sys.executable, "-m", "pip",
        "install", "groq", "python-dotenv"
    ])

    from groq import Groq
    from dotenv import load_dotenv


# Load environment variables
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Please configure your .env file."
    )


# Initialize Groq client
client = Groq(api_key=API_KEY)

active_model = None

print("\nFetching available models from Groq...")

# Get available models
try:
    available_models = [
        model.id for model in client.models.list().data
    ]

    print("Available models:", available_models)

except Exception as e:
    print("Failed to fetch model list:", e)
    available_models = []


# Candidate models
candidate_models = list(dict.fromkeys(
    available_models + [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "gemma2-9b-it"
    ]
))


# Check model availability
for model in candidate_models:

    try:

        client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "ping"}
            ],
            max_completion_tokens=10
        )

        active_model = model

        print(f"\nSuccess: Using model '{active_model}'")

        break

    except Exception as e:

        print(f"Model '{model}' failed: {e}")


if not active_model:

    raise RuntimeError(
        "None of the candidate models are accessible."
    )


# System prompt
system_message = {
    "role": "system",
    "content": (
        "You are a helpful, friendly AI assistant. "
        "Provide clear and accurate answers. "
        "Remember the previous conversation when answering "
        "follow-up questions."
    )
}


# Context window configuration
MAX_HISTORY_MESSAGES = 10

messages = [system_message]


# Display chatbot information
print("\n===================================")
print("       GROQ AI CHATBOT")
print("===================================")

print("Model:", active_model)
print("Context Window: Last 10 messages")
print("\nCommands:")
print("  exit  - End conversation")
print("  reset - Clear conversation history")
print("===================================\n")


# Main chatbot loop
while True:

    try:

        user_input = input("You: ").strip()

    except KeyboardInterrupt:

        print("\n\nGoodbye!")
        break


    # Exit command
    if user_input.lower() in ["exit", "quit"]:

        print("\nGoodbye!")
        break


    # Reset conversation
    if user_input.lower() == "reset":

        messages = [system_message]

        print("\nConversation history cleared!\n")

        continue


    # Ignore empty input
    if not user_input:

        continue


    # Add user message
    messages.append({
        "role": "user",
        "content": user_input
    })


    try:

        completion = client.chat.completions.create(

            model=active_model,

            messages=messages,

            temperature=0.7,

            max_completion_tokens=1024,

            top_p=1,

            stream=False
        )


        # Get chatbot response
        response = completion.choices[0].message.content

        if not response:
            response = "I couldn't generate a response."


        print(f"\nAI: {response}\n")


        # Save assistant response
        messages.append({
            "role": "assistant",
            "content": response
        })


        # Maintain only the last 10 conversation messages
        recent_messages = messages[1:][-MAX_HISTORY_MESSAGES:]

        messages = [system_message] + recent_messages


    except Exception as e:

        # Remove failed user message
        if messages and messages[-1]["role"] == "user":
            messages.pop()

        print(f"\nError during generation: {e}\n")
