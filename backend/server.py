import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from pydantic import BaseModel

from backend.tools import RETRIEVE_INFORMATION_TOOL, call_tool

load_dotenv()

if not os.environ.get("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY environment variable is required")

client = OpenAI()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SYSTEM_PROMPT = (
    "You are a helpful assistant. Use the retrieve_information tool to look up "
    "relevant passages from the document corpus before answering questions "
    "about it. Answer only from retrieved information when relevant."
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    answer: str


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": request.message},
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=[RETRIEVE_INFORMATION_TOOL],
    )
    choice = response.choices[0].message

    if choice.tool_calls:
        messages.append(choice.model_dump())
        for tool_call in choice.tool_calls:
            arguments = json.loads(tool_call.function.arguments)
            result = call_tool(tool_call.function.name, arguments)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
        )
        choice = response.choices[0].message

    return ChatResponse(answer=choice.content or "")
