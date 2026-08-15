from dotenv import load_dotenv

load_dotenv()

import os

print("TRACING:", os.getenv("LANGSMITH_TRACING"))
print("PROJECT:", os.getenv("LANGSMITH_PROJECT"))
print(
    "API KEY:",
    "SET" if os.getenv("LANGSMITH_API_KEY") else "MISSING"
)

from langchain_core.runnables import RunnableLambda


def test_function(x):
    return x * 2


chain = RunnableLambda(test_function)

result = chain.invoke(5)

print("Result:", result)
print("LangSmith test completed.")