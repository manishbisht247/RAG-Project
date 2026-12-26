
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    api_key=os.getenv("GEMINI_API_KEY"),
    max_output_tokens=1024,
)


def generate_response(prompt):
    response = llm.invoke(prompt)
    return response.content


if __name__ == "__main__":

    response = generate_response(
        "Explain Retrieval Augmented Generation in simple words."
    )

    print(response)
