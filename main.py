"""
Entry point: run the deep-search pipeline against a query.

Usage:
    export GOOGLE_API_KEY="your-gemini-api-key"
    python main.py "Find recent funding rounds for AI-native fintech startups"
"""

import asyncio
import sys

from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from agents import root_agent

APP_NAME = "deep_search_agent"
USER_ID = "demo_user"
SESSION_ID = "demo_session"


async def run(query: str) -> None:
    session_service = InMemorySessionService()
    await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID
    )
    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )

    message = types.Content(role="user", parts=[types.Part(text=query)])

    print(f"\n=== Deep Search: {query} ===\n")
    async for event in runner.run_async(
        user_id=USER_ID, session_id=SESSION_ID, new_message=message
    ):
        if event.author:
            # show which agent is acting (planner, searchers, synthesizer, validator)
            print(f"[{event.author}]")
        if event.is_final_response() and event.content and event.content.parts:
            print("\n--- FINAL REPORT ---")
            print(event.content.parts[0].text)


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]) or "Summarize the latest trends in agentic AI for enterprises"
    asyncio.run(run(q))
