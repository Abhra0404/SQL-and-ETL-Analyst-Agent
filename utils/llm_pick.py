from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()


def pick_llm(level: str):
    """
    Picks the appropriate LLM provider and model.

    Args:
        level (str): The level of the question, can be "low", "medium", or "high".

    Returns:
        A LangChain chat model instance.
    """
    if level.lower() == "low":
        model = "openai/gpt-oss-20b"
    elif level.lower() == "medium":
        model = "openai/gpt-oss-20b"
    elif level.lower() == "high":
        model = "openai/gpt-oss-120b"
    elif level.lower() == "groq":
        model = "openai/gpt-oss-20b"
    else:
        raise ValueError(f"Unsupported level: {level}")

    return ChatGroq(model=model, temperature=0)

if __name__ == "__main__":
    llm_obj = pick_llm("low")  
    print(llm_obj.invoke("What is the capital of France?"))
