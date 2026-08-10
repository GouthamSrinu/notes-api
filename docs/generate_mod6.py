"""One-off script to generate docs/mod-6-mcp.pdf.

Not part of the app -- run manually whenever the Module 6 writeup needs
regenerating:
    python docs/generate_mod6.py
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Paragraph

from _pdf_common import body, build_doc, code_block, draw_arrow, draw_box, h1, h2, linear_pipeline_diagram, subtitle_style, title_style

OUTPUT_PATH = Path(__file__).parent / "mod-6-mcp.pdf"
SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

server_source = (SCRIPTS_DIR / "module6_mcp_server.py").read_text(encoding="utf-8")
client_source = (SCRIPTS_DIR / "module6_client.py").read_text(encoding="utf-8")
agent_source = (SCRIPTS_DIR / "module6_agent.py").read_text(encoding="utf-8")


def mcp_agent_loop_diagram() -> Drawing:
    """Same cyclic shape as Module 1's hand-built tool loop -- deliberately, since
    that's the actual point: MCP standardizes the loop, it doesn't replace it."""
    d = Drawing(460, 240)
    user = (20, 190, 140, 32)
    agent = (250, 190, 140, 32)
    decision = (250, 110, 140, 32)
    execute = (250, 30, 140, 32)
    final = (20, 110, 140, 32)

    draw_box(d, *user, label="User question")
    draw_box(d, *agent, label="Agent\n(create_agent + model)")
    draw_box(d, *decision, label="Model requests\na tool call?")
    draw_box(d, *execute, label="MCP client --stdio-->\nMCP server --> DB")
    draw_box(d, *final, label="Final answer")

    draw_arrow(d, user[0] + user[2], user[1] + 16, agent[0], agent[1] + 16)
    draw_arrow(d, agent[0] + 70, agent[1], decision[0] + 70, decision[1] + decision[3])
    draw_arrow(d, decision[0], decision[1] + 16, final[0] + final[2], final[1] + 16, label="no\n(final answer)")
    draw_arrow(d, decision[0] + 70, decision[1], execute[0] + 70, execute[1] + execute[3], label="yes")
    draw_arrow(d, execute[0] + execute[2], execute[1] + 16, 420, execute[1] + 16, head=False)
    draw_arrow(d, 420, execute[1] + 16, 420, agent[1] + 16, head=False)
    draw_arrow(d, 420, agent[1] + 16, agent[0] + agent[2], agent[1] + 16, label="tool result\nappended, loop")
    return d


story = []

story.append(Paragraph("Module 6: MCP (Model Context Protocol)", title_style))
story.append(
    Paragraph(
        "Packaging a tool as a standalone MCP server, connecting to it two different "
        "ways, and an empirical comparison of two local models on the exact same "
        "tool-calling task -- with two genuinely different failure modes.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Module 1 built a tool-calling loop by hand -- a schema describing "
        "<font face='Courier'>get_current_time()</font>, and a Python "
        "<font face='Courier'>for</font> loop deciding when to actually run it. That "
        "schema and that loop lived inside one script, wired for that one script only. "
        "<b>MCP</b> packages the same idea -- tools a model can call -- as a standalone, "
        "reusable service: any MCP-aware client can connect to an MCP server and use its "
        "tools, without either side writing custom integration code for the other. This "
        "module builds a small real one (exposing a tool that reads from this app's own "
        "notes database) and connects to it two ways: a bare-bones client we write "
        "ourselves, and a LangGraph agent that decides on its own when to call it.",
        body,
    )
)

story.append(Paragraph("scripts/module6_mcp_server.py -- the server", h1))
story.append(
    Paragraph(
        "<font face='Courier'>FastMCP</font> mirrors FastAPI's own decorator style -- "
        "<font face='Courier'>@mcp.tool()</font> is the MCP equivalent of "
        "<font face='Courier'>@app.get(...)</font>. It inspects the decorated function and "
        "<i>auto-generates</i> the tool's schema: the docstring becomes the "
        "description a model sees when deciding whether to use the tool, and the type "
        "hints become its input schema. In Module 1 that schema was hand-written JSON; "
        "here it's derived from ordinary Python.",
        body,
    )
)
story.append(Paragraph("scripts/module6_mcp_server.py", h2))
story.append(code_block(server_source))
story.append(
    Paragraph(
        "One difference from this app's FastAPI routes: those use "
        "<font face='Courier'>Depends(get_db)</font> for a database session, since "
        "FastAPI manages that per-request. An MCP tool function isn't a FastAPI request "
        "handler, so the session is opened and closed by hand inside the function instead.",
        body,
    )
)

story.append(Paragraph("scripts/module6_client.py -- a bare-bones client", h1))
story.append(
    Paragraph(
        "An MCP client connects to a server over a <i>transport</i>. The simplest one, "
        "used here, is <b>stdio</b>: the client spawns the server as a subprocess and "
        "the two talk over that process's standard input/output -- the same mechanism "
        "behind a shell pipe like <font face='Courier'>cmd1 | cmd2</font>, just automated "
        "by a library instead of a shell. Other transports exist for a server that's "
        "already running as its own network service; stdio fits a server with no reason "
        "to run except when a client needs it, which is the case here.",
        body,
    )
)
story.append(code_block(client_source))
story.append(linear_pipeline_diagram(["MCP client\n(spawns subprocess)", "MCP server\n(stdio pipe)", "Postgres\n(notes table)"]))
story.append(
    Paragraph(
        "Running this printed the auto-generated schema for <font face='Courier'>"
        "list_notes</font> (a <font face='Courier'>limit</font> property, type integer, "
        "default 5 -- exactly what the type hint said) and then three real rows from the "
        "actual database, including a note the user had written months earlier that "
        "listed this exact curriculum. Worth calling out one non-obvious mechanic in that "
        "output: the Python function returns <font face='Courier'>list[dict]</font>, but "
        "the result came back as three <i>separate</i> <font face='Courier'>TextContent</"
        "font> blocks, not one block containing a JSON array. MCP results are always a "
        "list of content blocks (text, image, ...) -- FastMCP serializes each item of a "
        "returned list into its own block, which is an MCP-level convention, not something "
        "the return type annotation controls.",
        body,
    )
)

story.append(Paragraph("scripts/module6_agent.py -- a model that decides for itself", h1))
story.append(
    Paragraph(
        "<font face='Courier'>langchain_mcp_adapters.tools.load_mcp_tools(session)</font> "
        "takes the same kind of <font face='Courier'>ClientSession</font> as above and "
        "converts every tool the server exposes into real LangChain "
        "<font face='Courier'>BaseTool</font> objects. <font face='Courier'>create_agent"
        "</font> (from <font face='Courier'>langchain.agents</font> -- the current home for "
        "this after <font face='Courier'>langgraph.prebuilt.create_react_agent</font> was "
        "deprecated in favor of it) is LangGraph's built-in version of Module 1's loop: "
        "same shape -- model decides, tool runs, result returns, repeat until a final "
        "answer -- just implemented for you rather than hand-written as a "
        "<font face='Courier'>for</font> loop.",
        body,
    )
)
story.append(code_block(agent_source))
story.append(mcp_agent_loop_diagram())
story.append(
    Paragraph(
        "That's deliberately the same cyclic shape as Module 1's own loop diagram. "
        "That similarity <i>is</i> the point of this module: MCP plus "
        "<font face='Courier'>create_agent</font> didn't invent a new mechanism, they "
        "standardized and packaged the exact same one.",
        body,
    )
)

story.append(Paragraph("Two SDK surprises worth remembering", h1))
story.append(
    Paragraph(
        "<b>The <font face='Courier'>mcp</font> package renamed <font face='Courier'>"
        "FastMCP</font>.</b> The latest version at the time (2.0.0) restructured the SDK "
        "and renamed <font face='Courier'>FastMCP</font> to <font face='Courier'>MCPServer"
        "</font> (moved to <font face='Courier'>mcp.server.mcpserver</font>) -- so "
        "<font face='Courier'>from mcp.server.fastmcp import FastMCP</font>, the "
        "import nearly every current tutorial uses, genuinely doesn't exist in that "
        "version. This was diagnosed by checking directly rather than assuming an editor "
        "problem (several rounds of Pylance/interpreter troubleshooting turned out to be "
        "chasing the wrong cause entirely) -- pinning <font face='Courier'>mcp==1.29.0</font> "
        "restored the classic API most documentation still assumes.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>The MCP Inspector's default launch is environment-isolated.</b> "
        "<font face='Courier'>mcp dev</font> normally opens a web UI (the Inspector) for "
        "poking at a server's tools by hand -- but it launches the server via "
        "<font face='Courier'>uv run --with mcp mcp run ...</font>, which builds a fresh, "
        "isolated environment on the fly. That environment has no knowledge of this "
        "project's venv, its installed packages, or its <font face='Courier'>app</font> "
        "package, and <font face='Courier'>PYTHONPATH</font> set in the parent shell "
        "doesn't reach it either. Rather than fight that isolation (the real fix would be "
        "packaging this project properly with a <font face='Courier'>pyproject.toml</font>), "
        "we skipped the Inspector and wrote <font face='Courier'>module6_client.py</font> "
        "ourselves -- using this project's own venv Python via <font face='Courier'>-m</"
        "font>, the same way every other module already runs.",
        body,
    )
)

story.append(Paragraph("A real model comparison: two failure modes, not one", h1))
story.append(
    Paragraph(
        "With the agent wired up, the obvious next question was whether "
        "<font face='Courier'>qwen2.5-agent</font> (Module 1's model) would show the same "
        "weakness here that it did there. It did, and worse. Asked 'what are my 3 most "
        "recent notes,' it called <font face='Courier'>list_notes</font> with identical "
        "arguments <b>four times in a row</b>, getting back the identical three notes each "
        "time, then finally stopped calling tools and produced a <i>fabricated note object</i> "
        "(a made-up id and title, in the same JSON shape as the real tool results) instead "
        "of an actual answer -- a hallucination dressed up to look like real data, with no "
        "error or warning anywhere in the output. Adding an explicit "
        "<font face='Courier'>system_prompt</font> telling it to stop once it had the data "
        "made <i>no measurable difference</i> -- a direct, second confirmation of Module "
        "1's own conclusion that this specific weakness in this specific model doesn't "
        "respond to prompt wording.",
        body,
    )
)
story.append(
    Paragraph(
        "A second local model, <font face='Courier'>gemma4:e4b</font> (added specifically "
        "to test this), handled the identical request in exactly one tool call, then wrote "
        "a correct answer using the real titles it got back. A clean win for a newer, "
        "differently-trained model on the failure mode Module 1 already documented.",
        body,
    )
)
story.append(
    Paragraph(
        "But running Module 1's own original test -- <font face='Courier'>module1_tool_loop."
        "py</font>'s raw, hand-built loop, asking for the current time -- against "
        "<font face='Courier'>gemma-agent</font> surfaced a <i>different</i> failure "
        "entirely: the model never actually invoked the structured tool-calling mechanism "
        "at all. It printed <font face='Courier'>{\"tool_calls\": [{\"function\": "
        "\"get_current_time\", \"arguments\": {}}]}</font> as plain response text -- text "
        "that merely <i>looks like</i> a tool call -- while the API's real, structured "
        "<font face='Courier'>tool_calls</font> field stayed empty. Since the loop's exit "
        "condition is exactly <font face='Courier'>if not message.tool_calls</font>, it "
        "correctly treated this as a valid final answer and printed it -- on the very "
        "first iteration, no looping, no error, and no actual answer either.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>The real conclusion isn't 'which model wins.'</b> The same model did "
        "meaningfully better on the LangChain/MCP-wrapped path and meaningfully worse, in "
        "a sneakier way, on the raw OpenAI-style function-calling path -- almost certainly "
        "because those two paths shape the request to the model differently under the "
        "hood, in ways this project didn't fully trace down. Model tool-use reliability "
        "depends on the exact integration shape being used, not just which model was "
        "picked off a leaderboard -- which means the only trustworthy test is the actual "
        "path a real feature will use, not a similar-looking one.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "MCP standardizes Module 1's exact tool-calling loop as a reusable, standalone service "
    "-- it's the same mechanism (schema description, model requests a call, code executes it, "
    "result returns), not a new one, just no longer wired into one specific script.",
    "FastMCP's @mcp.tool() auto-generates a tool's schema from its docstring and type hints, "
    "the same way Module 1's schema was hand-written JSON -- the description a model sees IS "
    "the docstring, worth writing deliberately rather than as an afterthought.",
    "MCP tool results are always a list of content blocks -- a function returning list[dict] "
    "comes back as one content block per list item, not one block containing the whole list.",
    "langchain-mcp-adapters' load_mcp_tools bridges an MCP ClientSession into real LangChain "
    "tools, letting an MCP server's tools be handed straight to a LangGraph/LangChain agent.",
    "Fast-moving SDKs (this module hit two: mcp's FastMCP->MCPServer rename, and langgraph's "
    "create_react_agent->langchain.agents.create_agent deprecation) mean checking a package's "
    "actual installed API directly is often faster and more reliable than trusting a tutorial's "
    "remembered import path.",
    "A model that fixes one documented failure mode isn't reliably fixed everywhere -- the same "
    "model (gemma4:e4b) solved Module 1's original tool-loop weakness on one integration path "
    "and produced a different, sneakier failure (silently skipping the tool entirely) on "
    "another. Test the exact path a feature will actually use.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 6: MCP (Model Context Protocol)")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
