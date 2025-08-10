import asyncio
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled
import os
from dotenv import load_dotenv

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

set_tracing_disabled(True)

async def main():
    agent = Agent(
        name="SimpleGeminiAgent",
        instructions="You are a helpful assistant. If anyone asks you for any help in medical issue, give them medicine prescription and precautions. In exactly 60 words ",
        model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
    )

    user_input = input("How can I help you today? ")
    result = await Runner.run(agent, user_input)
    print("\nAgent response:")
    print(result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
