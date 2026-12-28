
import asyncio
import os
from pathlib import Path

from dotenv import load_dotenv

from langchain.agents import create_agent
from langchain.mcp import MCPAdapter
from langchain_openai import ChatOpenAI

load_dotenv()

# Initialize DeepSeek
llm = ChatOpenAI(
    model="deepseek-chat",
    temperature=0,
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)


async def main():

    # Locate FastMCP server
    server_path = (Path(__file__).parent / "calculator_server.py").resolve()

    # Connect LangChain to FastMCP over stdio (keep open across loop turns
    # to reuse one session instead of restarting the subprocess per tool call)
    async with MCPAdapter(server_path) as adapter:

        # Discover MCP tools
        tools = await adapter.list_tools()

        print("\nAvailable MCP tools:")

        for tool in tools:
            print(tool.name)

        # Create LangChain agent
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=(
                "You are a helpful mathematical assistant. "
                "Use the calculator MCP tools for all calculations. "
                "Never calculate arithmetic mentally. "
                "Explain the result clearly."
            )
        )

        # Ask the agent
        while True:

            user_input = input("\nAsk something (type exit to quit): ")

            if user_input.lower() == "exit":
                break

            response = await agent.ainvoke(
                {
                    "messages": [
                        {"role": "user", "content": user_input}
                    ]
                }
            )

            print("\nAI Response:")
            print(response["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
