import asyncio
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled
from dotenv import load_dotenv
import os

load_dotenv()
gemini_api_key=os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

set_tracing_disabled(True)
mood_agent=Agent(
        name="MoodAnalyzer",
        instructions=(
            "You are a kind helper. Look at what the user says and reply with one word that shows how they feel: happy, sad, stressed, or neutral."
        ),
        model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
    )

activity_agent=Agent(
        name="Activitysuggester",
        instructions=(
            "You are a helpful assistant. Suggest a relaxing activity in about 50 words if the mood is sad or stressed. If the mood is happy or neutral, respond with 1 motivation advice "
            ),
            model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
    )

async def main():
    print("Type 'quit' to end the program")
    
    while True:
        user_message = input("\nHow are you feeling today?")
        if user_message.lower() == "quit":
            print("Bye!")
            break

        mood_result = await Runner.run(mood_agent, user_message)
        mood = mood_result.final_output.strip().lower()

        print(f"Mood detected: {mood}")

        if mood in ("sad", "stressed"):
            prompt = f"The user's mood is '{mood}'. Suggest a calming activity."
        else:
            prompt = f"The user's mood is '{mood}'. Give positive advice or encouragement."

        suggestion_result=await Runner.run(activity_agent, prompt)

        print("\nsuggestion")
        print(suggestion_result.final_output)

if __name__ == "__main__":
    asyncio.run(main())