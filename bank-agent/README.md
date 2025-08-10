# input_guardrail checks that the input going into your LLM is "safe" 
# output_guardrail checks that the output from your LLM is "safe".
# Guardrails work alongside your agents to check user input.
# For example, if you have a slow, costly model helping customers, a guardrail uses a    fast, cheap model to spot bad or unwanted requests.
# if it finds any, it stops the expensive model from running, saving time and money.

Input guardrails work in three simple steps:

The guardrail gets the same input as the agent.

It checks the input and gives a result.

If a problem is found (tripwire triggered), it raises an error to handle the issue.

Guardrails only check user input for the first agent, and each agent has its own guardrails because they are connected to that agent’s job. This keeps things clear and organized.

If the input or output breaks the guardrail rules, the guardrail sends an alert called a tripwire. When this happens, the system stops the agent immediately by raising an error, so nothing wrong goes through.

**SUMMARY**
What this MiniBank code does and how it works — simply:
Setup and configuration:

It loads your Gemini API key from a .env file to securely access the AI service.

It creates a client (AsyncOpenAI) to talk to the Gemini API asynchronously (meaning it can handle many requests efficiently without waiting for each one to finish).

Guardrails to keep things safe and on track:

**Input guardrail**: Before processing what the user types, the code checks if the input is one of the allowed commands: "balance", "deposit", "withdraw", or "quit".

If the input is not one of these, the system stops and tells the user to enter a valid command.

**Output guardrail**: After the AI generates a response, the code checks if the output contains any forbidden words like "password", "secret", or "ssn". If it does, it stops to avoid leaking sensitive info.

Multiple agents for different tasks:

**BalanceHandler agent**: Answers questions related to the user's account balance.

**TransactionHandler agent**: Handles deposit and withdrawal requests, updating the balance accordingly.

Main MiniBank agent: This is the "orchestrator" that reads the user command, decides which specialized agent to delegate to, or whether to quit.

Main program loop:

The program continuously asks the user to enter a command.

If the user types "quit", it says goodbye and stops.

For any other command, it:

Checks if the input passes the guardrail (is a valid command).

Runs the main agent to handle the command.

If the command is balance-related, it runs the balance agent to respond.

If the command is deposit or withdraw, it runs the transaction agent.

Prints the responses from the agents to the user.

Error handling:

If input or output guardrails detect invalid or unsafe data, the program catches these errors and prints an appropriate message.