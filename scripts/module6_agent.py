import asyncio
import sys

from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.core.config import get_settings

settings = get_settings()

model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="gemma-agent"
)

async def main():
    server_params= StdioServerParameters(
        command=sys.executable,
        args=["-m", "scripts.module6_mcp_server"],
    )

    async with stdio_client(server_params) as (read,write):
        async with ClientSession(read,write) as session:
            await session.initialize()
            tools =  await load_mcp_tools(session)
            agent = create_agent(model,tools,system_prompt="Once a tool call returns results, answer the user's question "
                  "directly using that data. Do not call the same tool again if "
                  "you already have what you need. answer in plain prose, not JSON",)

            result = await agent.ainvoke(
                {
                "messages":[("user","What are my 3 most recent notes? Just list the titles.")]})
            print(result["messages"][-1].content)
            
asyncio.run(main())