from sacco_assistant import ask_sacco

TEST_QUESTIONS = [
    "What is my balance?",
    "Can you tell me how much money I have in my SACCO account?",
    "What amount is in my account?",
    "Please check my member balance.",
    "How much have I saved in the SACCO?",
]


if __name__ == "__main__":
    for number, question in enumerate(TEST_QUESTIONS, start=1):
        print(f"\nTest {number}: {question}")
        print(f"Answer: {ask_sacco(question)}")
