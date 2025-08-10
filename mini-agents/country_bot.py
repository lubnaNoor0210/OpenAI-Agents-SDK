import asyncio
from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled
from dotenv import load_dotenv
import os

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=gemini_api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

set_tracing_disabled(True)

capital_agent = Agent(
    name="CapitalFinder",
    instructions=(
        "Given a country name, respond with the capital city only."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

language_agent = Agent(
    name="LanguageFinder",
    instructions=(
        "Given a country name, respond with the 3 languages spoken there only."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

population_agent = Agent(
    name="PopulationFinder",
    instructions=(
        "Given a country name, respond with the approximate population only."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

orchestrator_agent = Agent(
    name="CountryInfoOrchestrator",
    instructions=(
        "You are a helpful assistant who gathers info about a country. "
        "Use the three tools to get the capital, language, and population, and combine them into a concise paragraph."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

async def main():
    print("Type 'quit' to exit.")

    while True:
        country = input("\nEnter a country name: ").strip()
        if country.lower() == "quit":
            print("Bye!")
            break

        capital_result = await Runner.run(capital_agent, country)
        language_result = await Runner.run(language_agent, country)
        population_result = await Runner.run(population_agent, country)

        combined_info = (
            f"Capital: {capital_result.final_output.strip()}\n"
            f"Languages: {language_result.final_output.strip()}\n"
            f"Population: {population_result.final_output.strip()}\n"
        )

        final_result = await Runner.run(orchestrator_agent, combined_info)

        print("\nCountry Bot:")
        print(final_result.final_output)

if __name__ == "__main__":
    asyncio.run(main())
