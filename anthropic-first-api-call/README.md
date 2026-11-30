By the end of today you will have:
1. Set up the OpenAI or Anthropic SDK
2. Make a completion request
3. Understand tokens and costs

Steps

STEP 1
Install the Anthropic SDK and set up your API key in a .env file. Never hardcode API keys in your script:

pip install anthropic python-dotenv

Create a file called .env in your project folder:

ANTHROPIC_API_KEY=your_key_here
STEP 2
Write your first API call. This sends a question to Claude and prints the answer:

import anthropic
import os
from dotenv import load_dotenv

load_dotenv()
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

question = input("Ask me anything: ")

message = client.messages.create(
    model="claude-haiku-4-5",
    max_tokens=1024,
    messages=[{"role": "user", "content": question}]
)

print("Answer:", message.content[0].text)
print(f"Tokens used: {message.usage.input_tokens} in, {message.usage.output_tokens} out")
Ask me anything: What is M-Pesa?
Answer: M-Pesa is a mobile phone-based money transfer and payment service...
Tokens used: 12 in, 87 out
STEP 3
Understand tokens and cost. Every word you send and every word Claude returns costs tokens. Here is how the cost breaks down:

Input tokens
The words you send: your question, your system prompt, and the conversation history. You pay for all of it.
Output tokens
The words Claude sends back. Output tokens are more expensive than input tokens. Keep responses focused.
Max tokens
You set a limit on how long the response can be. Set it just above what you need, not to 4096 by default.
Cost estimate
Claude Haiku is the most affordable. For a business chatbot handling 100 questions per day, expect under KES 50 per day at Haiku pricing.
STEP 4
Test your script with three different types of questions and compare the output. Good questions to test:

A factual question: "What documents does a new business need to register in Kenya?"
FACTUAL
A calculation question: "If I sell 200 units at KES 450 each and my costs are KES 62,000, what is my profit?"
MATH
A writing question: "Write a 3-sentence WhatsApp message to a client who has not paid their invoice."
WRITING
STEP 5
Add error handling so your script does not crash when the API is unavailable or returns an error:

try:
    message = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": question}]
    )
    print(message.content[0].text)
except anthropic.APIConnectionError:
    print("No internet connection. Check your connection and try again.")
except anthropic.AuthenticationError:
    print("API key is wrong or expired. Check your .env file.")
except anthropic.RateLimitError:
    print("Too many requests. Wait 60 seconds and try again.")