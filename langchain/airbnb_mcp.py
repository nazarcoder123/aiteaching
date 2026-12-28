import asyncio
import os
import shutil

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
    base_url="https://api.deepseek.com",
)


async def main():
    # Resolve npx path so stdio spawning works reliably on Windows (npx.cmd)
    npx_cmd = shutil.which("npx")
    if not npx_cmd:
        raise FileNotFoundError(
            "Could not find 'npx' on PATH. Install Node.js to run the Airbnb MCP server."
        )

    # Connect LangChain to the Airbnb MCP server (MCPConfig shape)
    config = {
        "mcpServers": {
            "airbnb": {
                "command": npx_cmd,
                "args": [
                    "-y",
                    "@openbnb/mcp-server-airbnb",
                ],
            }
        }
    }

    async with MCPAdapter(config) as adapter:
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
                "You are a helpful travel assistant. "
                "Use the Airbnb MCP tools to search for listings and fetch listing details. "
                "Present prices, ratings, locations, and direct links clearly."
            ),
        )

        # Interactive loop
        while True:
            user_input = input("\nAsk about Airbnb listings (type exit to quit): ")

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
