import asyncio
from openai import AsyncOpenAI
from agents import (
    Agent,
    OpenAIChatCompletionsModel,
    Runner,
    set_tracing_disabled,
    InputGuardrail,
    OutputGuardrail,
    GuardrailFunctionOutput,
)
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)

set_tracing_disabled(True)

VALID_COMMANDS = ["balance", "deposit", "withdraw", "quit"]

async def bank_input_guardrail(ctx, agent, input_text) -> GuardrailFunctionOutput:
    input_lower = input_text.strip().lower()
    is_valid = input_lower in VALID_COMMANDS
    reasoning = "Valid command." if is_valid else "Invalid command. Allowed: balance, deposit, withdraw, quit."
    return GuardrailFunctionOutput(
        output_info={"is_valid": is_valid, "reasoning": reasoning},
        tripwire_triggered=not is_valid,
    )

async def bank_output_guardrail(ctx, agent, output_text) -> GuardrailFunctionOutput:
    forbidden = ["password", "secret", "ssn"]
    contains_forbidden = any(word in output_text.lower() for word in forbidden)
    reasoning = "Output is clean." if not contains_forbidden else "Output contains forbidden words."
    return GuardrailFunctionOutput(
        output_info={"is_clean": not contains_forbidden, "reasoning": reasoning},
        tripwire_triggered=contains_forbidden,
    )

balance_agent = Agent(
    name="BalanceHandler",
    instructions="You handle balance inquiries. Respond with the user's current balance in a friendly way.",
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

transaction_agent = Agent(
    name="TransactionHandler",
    instructions="You handle deposits and withdrawals. Confirm the transaction and update balance accordingly.",
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
)

main_agent = Agent(
    name="MiniBankAgent",
    instructions=(
        "You are a mini banking assistant. "
        "If user asks about balance, delegate to BalanceHandler. "
        "If user wants to deposit or withdraw, delegate to TransactionHandler. "
        "If the user wants to quit, end the conversation politely."
    ),
    model=OpenAIChatCompletionsModel(model="gemini-2.0-flash", openai_client=client),
    input_guardrails=[InputGuardrail(guardrail_function=bank_input_guardrail)],
    output_guardrails=[OutputGuardrail(guardrail_function=bank_output_guardrail)],
)

async def main():
    print("Welcome to MiniBank! Type your command (balance, deposit, withdraw, quit).")

    while True:
        user_input = input("\nEnter command: ").strip().lower()
        if user_input == "quit":
            print("Thank you for using MiniBank. Goodbye!")
            break

        try:
            main_result = await Runner.run(main_agent, user_input)
            print("MiniBank says:", main_result.final_output)

            if "balance" in user_input:
                balance_result = await Runner.run(balance_agent, user_input)
                print("BalanceHandler:", balance_result.final_output)
            elif "deposit" in user_input or "withdraw" in user_input:
                transaction_result = await Runner.run(transaction_agent, user_input)
                print("TransactionHandler:", transaction_result.final_output)

        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    asyncio.run(main())
