import openai
import google.generativeai as ai
from getpass import getpass
import os
from pathlib import Path


def load_credentials():
    credentials_file = Path(__file__).with_name("credentials.env")
    if not credentials_file.exists():
        credentials_file = Path(__file__).with_name("Credentials.env")
    if not credentials_file.is_file():
        return

    for line in credentials_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        key, separator, value = line.partition("=")
        if not separator:
            raise ValueError(f"Invalid credentials entry in {credentials_file}")
        os.environ.setdefault(key.strip(), value.strip())


load_credentials()


def getCompletion(prompt, model="gpt-4o"):
    if model == "gpt-4o":
        openai.api_key = os.getenv("OPENAI_API_KEY") or getpass(
            "Enter OpenAI API key: "
        )
        messages = [{"role": "user", "content": prompt}]
        try:
            response = openai.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.1,
            )
        except openai.RateLimitError as error:
            if (
                error.code in {"insufficient_quota", "billing_hard_limit_reached"}
                or error.type == "insufficient_quota"
            ):
                return getCompletion(prompt, model="gemini-helium")
            raise
        return response.choices[0].message.content

    if model == "gemini-helium":
        ai.configure(
            api_key=os.getenv("GEMINI_API_KEY") or getpass("Enter Gemini API key: ")
        )
        gemini_model = ai.GenerativeModel("gemini-helium")
        response = gemini_model.generate_content(prompt)
        return response.text

    return "LLM not configured!"


if __name__ == "__main__":
    response = getCompletion("Write me a poem on AI Hype")
    print(response)
