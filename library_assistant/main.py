from openai.agents import Agent, Runner, function_tool, input_guardrail, RunContextWrapper, dynamic_instruction, BaseModel, ModelSettings
from pydantic import BaseModel as PydanticBaseModel

BOOK_DB = {
    "1984": 3,
    "Brave New World": 2,
    "The Great Gatsby": 0,
    "To Kill a Mockingbird": 1,
}

LIBRARY_TIMINGS = "Monday to Friday, 9 AM to 6 PM. Closed on Saturday and Sunday."

class UserContext(PydanticBaseModel):
    name: str
    member_id: str

class GuardrailAgent(Agent):
    def run(self, query: str) -> bool:
        library_keywords = ["book", "library", "availability", "timings", "copies", "search"]
        return any(kw in query.lower() for kw in library_keywords)

@input_guardrail
def guardrail_input(query: str, context: UserContext) -> bool:
    agent = GuardrailAgent()
    return agent.run(query)

def is_valid_member(context: UserContext) -> bool:
    return context.member_id.startswith("LIB")

@function_tool
def search_book_tool(book_name: str) -> str:
    if book_name in BOOK_DB:
        return f"'{book_name}' is available in the library."
    else:
        return f"'{book_name}' is not found in the library."

@function_tool
def check_availability_tool(book_name: str, context: UserContext) -> str:
    if not is_valid_member(context):
        return "You must be a valid library member to check book availability."
    copies = BOOK_DB.get(book_name, None)
    if copies is None:
        return f"'{book_name}' is not found in the library."
    return f"There are {copies} copies of '{book_name}' available."

@function_tool
def library_timings_tool() -> str:
    return LIBRARY_TIMINGS

@dynamic_instruction
def personalize_instructions(context: UserContext) -> str:
    return f"Hello {context.name}, how can I assist you with library services today?"

class LibraryAgent(Agent):
    def __init__(self):
        super().__init__(
            tools=[search_book_tool, check_availability_tool, library_timings_tool],
            guardrails=[guardrail_input],
            model_settings=ModelSettings(model="gpt-4"),
            dynamic_instruction=personalize_instructions
        )

    def run(self, query: str, context: UserContext):
        if not guardrail_input(query, context):
            return "Sorry, I can only assist with library-related queries."
        responses = []
        if "search" in query.lower() or "find" in query.lower():
            for book in BOOK_DB.keys():
                if book.lower() in query.lower():
                    responses.append(search_book_tool(book))
        if "availability" in query.lower() or "copies" in query.lower():
            for book in BOOK_DB.keys():
                if book.lower() in query.lower():
                    responses.append(check_availability_tool(book, context))
        if "timing" in query.lower() or "open" in query.lower():
            responses.append(library_timings_tool())
        if not responses:
            responses.append("Please specify a book name or ask about library timings.")
        return " ".join(responses)

def main():
    user = UserContext(name="Alice", member_id="LIB123")
    agent = LibraryAgent()
    runner = Runner(agent)
    query = input("Ask your library assistant: ")
    context = RunContextWrapper(user)
    response = runner.run_sync(query, context)
    print(response)

if __name__ == "__main__":
    main()
