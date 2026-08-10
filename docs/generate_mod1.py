"""One-off script to generate docs/mod-1-foundations-raw-calls-tool-loops.pdf.

Not part of the app -- run manually whenever the Module 1 writeup needs
regenerating:
    python docs/generate_mod1.py
"""

import textwrap
from pathlib import Path

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Preformatted
from reportlab.graphics.shapes import Drawing

from _pdf_common import draw_arrow, draw_box, linear_pipeline_diagram

OUTPUT_PATH = Path(__file__).parent / "mod-1-foundations-raw-calls-tool-loops.pdf"

styles = getSampleStyleSheet()

title_style = styles["Title"]
h1 = ParagraphStyle("H1", parent=styles["Heading1"], spaceBefore=18, spaceAfter=8)
h2 = ParagraphStyle("H2", parent=styles["Heading2"], spaceBefore=12, spaceAfter=6)
body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=10.5, leading=15, spaceAfter=8)
code_style = ParagraphStyle(
    "Code",
    fontName="Courier",
    fontSize=7.6,
    leading=9.5,
)


def wrap_long_lines(source: str, width: int = 92) -> str:
    """Preformatted doesn't wrap -- a line longer than the frame just overflows
    silently past the page margin instead of breaking. Soft-wrap anything over
    `width` chars, continuing at the line's own indent + 4 spaces, so long
    lines (e.g. long string literals) stay fully visible in the PDF."""
    out = []
    for line in source.splitlines():
        if len(line) <= width:
            out.append(line)
            continue
        stripped = line.lstrip()
        indent = line[: len(line) - len(stripped)]
        wrapped = textwrap.wrap(
            stripped,
            width=max(width - len(indent), 20),
            initial_indent=indent,
            subsequent_indent=indent + "    ",
            break_long_words=False,
            break_on_hyphens=False,
        )
        out.extend(wrapped or [line])
    return "\n".join(out)


def code_block(text: str) -> Preformatted:
    """Plain Preformatted flowable -- Table wrapping doesn't paginate a tall
    single-row cell across pages, which broke on longer code listings."""
    return Preformatted(wrap_long_lines(text), code_style)


raw_call_source = (Path(__file__).parent.parent / "scripts" / "module1_raw_call.py").read_text(encoding="utf-8")
tool_loop_source = (Path(__file__).parent.parent / "scripts" / "module1_tool_loop.py").read_text(encoding="utf-8")


def tool_loop_diagram() -> Drawing:
    """The actual cycle a tool-calling loop runs -- not a straight pipeline like the
    other modules' chains, since control can return to the model repeatedly before
    a final answer is reached."""
    d = Drawing(460, 240)
    user = (20, 190, 140, 32)
    model = (250, 190, 140, 32)
    decision = (250, 110, 140, 32)
    execute = (250, 30, 140, 32)
    final = (20, 110, 140, 32)

    draw_box(d, *user, label="User question\n(added to messages)")
    draw_box(d, *model, label="Model\n(chat.completions.create)")
    draw_box(d, *decision, label="Response has\ntool_calls?")
    draw_box(d, *execute, label="Run real Python\nfunction, append result")
    draw_box(d, *final, label="Final answer\n(break loop)")

    draw_arrow(d, user[0] + user[2], user[1] + 16, model[0], model[1] + 16)
    draw_arrow(d, model[0] + 70, model[1], decision[0] + 70, decision[1] + decision[3])
    draw_arrow(d, decision[0], decision[1] + 16, final[0] + final[2], final[1] + 16, label="no tool_calls\n(final answer)")
    draw_arrow(d, decision[0] + 70, decision[1], execute[0] + 70, execute[1] + execute[3], label="tool_calls\npresent")
    draw_arrow(d, execute[0] + execute[2], execute[1] + 16, 420, execute[1] + 16, head=False)
    draw_arrow(d, 420, execute[1] + 16, 420, model[1] + 16, head=False)
    draw_arrow(d, 420, model[1] + 16, model[0] + model[2], model[1] + 16, label="result appended,\nloop continues")
    return d

story = []

story.append(Paragraph("Module 1: Foundations", title_style))
story.append(
    Paragraph(
        "Raw API calls and a hand-built tool-calling loop, against a self-hosted "
        "personal AI server (Ollama + LiteLLM + ngrok).",
        ParagraphStyle("Subtitle", parent=styles["Normal"], fontSize=12, textColor=colors.grey, spaceAfter=20),
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Before reaching for any agent framework, this module builds the two primitives "
        "every framework is secretly built on top of: (1) a raw API call -- sending a list "
        "of messages to a model and getting text back -- and (2) a hand-written tool-calling "
        "loop, the mechanism that lets a model 'use tools' at all. There is no separate "
        "'agent technology' underneath LangChain, LangGraph, or any other framework -- it is "
        "this exact loop, with bookkeeping layered on top. Building both by hand first means "
        "later modules read as 'oh, that's just this loop with extra structure' instead of "
        "a black box.",
        body,
    )
)

story.append(Paragraph("The infrastructure underneath", h1))
story.append(
    Paragraph(
        "All code in this module talks to a personal AI server running on the user's own "
        "hardware (RTX 4060, 8GB VRAM) instead of a paid cloud API. The stack: "
        "<b>Ollama</b> runs the actual models (<font face='Courier'>qwen2.5:7b-instruct</font> "
        "and <font face='Courier'>llama3.2:3b</font>) locally; <b>LiteLLM Proxy</b> sits in "
        "front of Ollama and exposes an OpenAI-compatible <font face='Courier'>/v1/chat/"
        "completions</font> endpoint, enforcing an API-key check before forwarding requests; "
        "<b>ngrok</b> tunnels that endpoint out to a public HTTPS URL, since the calling code "
        "runs on a separate office laptop that could not have VPN-style networking software "
        "installed on it. All three run as Windows services (via NSSM) so the server survives "
        "reboots without manual intervention.",
        body,
    )
)
story.append(
    Paragraph(
        "The key point for the code below: because LiteLLM speaks the OpenAI-compatible "
        "shape, the official <font face='Courier'>openai</font> Python SDK works against it "
        "unmodified -- the SDK has no idea the model behind the scenes is actually Qwen "
        "running on a home GPU rather than a real OpenAI model.",
        body,
    )
)

story.append(Paragraph("Step 1: The raw API call", h1))
story.append(
    Paragraph(
        "The simplest possible interaction: one list of messages in, one response out. "
        "This is stateless -- the server holds no memory of previous calls, which is why "
        "every subsequent call in Step 2 has to resend the entire growing conversation.",
        body,
    )
)
story.append(Paragraph("scripts/module1_raw_call.py", h2))
story.append(code_block(raw_call_source))
story.append(linear_pipeline_diagram(["messages\n(list of dicts)", "client.chat.completions.\ncreate(model=..., ...)", "response\n(plain text)"]))
story.append(
    Paragraph(
        "Notably absent from this call: any ability to look anything up, do real-time math, "
        "or know anything beyond what the model already learned during training. That "
        "limitation is exactly what Step 2 addresses.",
        body,
    )
)
story.append(
    Paragraph(
        "'Stateless' here means something specific and easy to underestimate: the server "
        "does not remember this call happened at all once it returns. There's no session, "
        "no conversation ID it's tracking internally -- ask the same question in a second, "
        "completely separate request with an empty <font face='Courier'>messages</font> "
        "list, and the model has no idea a previous exchange existed. Anything that looks "
        "like 'memory' in a chat product (ChatGPT, Claude.ai, this notes app's future AI "
        "features) is the calling application resending the accumulated history on every "
        "single request, not the model actually remembering between calls.",
        body,
    )
)

story.append(Paragraph("Step 2: The tool-calling loop", h1))
story.append(
    Paragraph(
        "The tool-calling mechanism, in five steps: (1) you describe available functions to "
        "the model upfront, as a <i>schema</i> -- a name, description, and expected inputs, "
        "in JSON Schema format; (2) the model can never execute anything itself -- it can "
        "only reply with normal text, or a structured request to call one of the described "
        "functions; (3) your own code checks the response, and if it's a tool request, "
        "<i>your code</i> actually runs the real function; (4) you send the function's "
        "result back to the model as a new message; (5) the model continues, now with real "
        "data available -- either calling another tool, or giving a final answer.",
        body,
    )
)
story.append(Paragraph("scripts/module1_tool_loop.py", h2))
story.append(code_block(tool_loop_source))

story.append(Paragraph("The loop's actual shape", h1))
story.append(tool_loop_diagram())
story.append(
    Paragraph(
        "Unlike every chain in later modules, this isn't a straight line -- it's a cycle. "
        "Control can bounce back to the model an arbitrary number of times (each trip "
        "around the right-hand loop is one full round-trip API call) before the 'no "
        "tool_calls' exit is finally taken. That open-endedness is exactly why the "
        "iteration cap discussed below isn't a defensive nice-to-have; without it, this "
        "diagram has no guaranteed exit at all.",
        body,
    )
)

story.append(Paragraph("Code walkthrough", h1))
story.append(
    Paragraph(
        "<b>The tool schema</b> (lines 28-37) is the model's <i>only</i> window into what "
        "<font face='Courier'>get_current_time()</font> does -- it never sees the Python "
        "source, only the name/description/parameters. Stripped to its shape, that schema "
        "is nothing more than this:",
        body,
    )
)
story.append(
    code_block(
        '{\n'
        '  "name": "get_current_time",\n'
        '  "description": "Get the current date and time in UTC.",\n'
        '  "parameters": {"type": "object", "properties": {}}\n'
        '}'
    )
)
story.append(
    Paragraph(
        "A misleading <font face='Courier'>description</font> here would still be trusted "
        "by the model exactly as written -- it has no way to check the description against "
        "what the function actually does, which matters a lot more once a real system has "
        "dozens of tools rather than one.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>The conversation list</b> (<font face='Courier'>messages</font>) accumulates every "
        "turn -- the user's question, the model's tool request, the tool's result, and "
        "eventually the model's final answer -- because the API itself is stateless and "
        "resends the full history on every call.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>The loop and its iteration cap</b> (<font face='Courier'>max_iterations</font>) "
        "exist specifically because a confused model can re-request the same tool "
        "indefinitely -- this cap turns 'might hang forever' into 'gives up gracefully after "
        "N tries,' which is essential in any real agent system, hand-built or "
        "framework-based.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>tool_call.id</b> links a specific tool result back to the specific request that "
        "asked for it -- required so the API can match them up when a single response "
        "contains multiple simultaneous tool requests.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>The trailing <font face='Courier'>for...else</font></b> is a Python-specific "
        "construct with no real JavaScript equivalent: the <font face='Courier'>else</font> "
        "block runs only if the loop finished every iteration <i>without</i> hitting "
        "<font face='Courier'>break</font> -- i.e., only if the model never gave a final "
        "answer within the allotted tries.",
        body,
    )
)

story.append(Paragraph("What we actually observed", h1))
story.append(
    Paragraph(
        "Running this loop against two different local models surfaced a genuine, useful "
        "lesson rather than a bug in the loop itself. Against "
        "<font face='Courier'>qwen2.5:7b-instruct</font>, the model repeatedly re-requested "
        "<font face='Courier'>get_current_time</font> even after receiving the result, "
        "hitting the iteration cap and giving up. Against "
        "<font face='Courier'>llama3.2:3b</font>, the model correctly stopped requesting "
        "tools, but its 'final answer' was just the raw JSON tool result echoed back verbatim "
        "(e.g. <font face='Courier'>{\"current_time_utc\": \"...\"}</font>) instead of a "
        "natural sentence. Adding a system prompt explicitly instructing 'answer in a natural "
        "sentence, never repeat raw tool output' did not change either model's behavior -- "
        "each model reverted to its own original failure mode.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>Conclusion:</b> the tool-calling loop mechanism itself is simple and, as built "
        "here, correct. What is genuinely hard is getting a small, locally-quantized model "
        "to reliably execute it -- these models are noticeably less consistent than frontier "
        "models (Claude/GPT-4-class) at the specific skill of synthesizing structured tool "
        "data into natural language, in ways that do not respond to prompt engineering alone. "
        "This is exactly why production agent systems often reserve the largest/frontier "
        "model specifically for the step of reasoning about tool results, even when using "
        "cheaper models elsewhere in the same pipeline.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "An 'agent' is not a separate technology -- it is this exact tool-calling loop, with extra bookkeeping layered on top by frameworks.",
    "The API is stateless: every call resends the full conversation history, which is why messages accumulates rather than being replaced.",
    "A tool's JSON Schema description is the model's entire understanding of that tool -- it never sees the implementing code.",
    "An iteration cap on any agentic loop is not optional -- a confused model can genuinely loop forever without one.",
    "Local, quantized models are meaningfully less reliable at multi-step tool-result reasoning than frontier hosted models, independent of prompt wording.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = SimpleDocTemplate(
    str(OUTPUT_PATH),
    pagesize=letter,
    leftMargin=0.85 * inch,
    rightMargin=0.85 * inch,
    topMargin=0.9 * inch,
    bottomMargin=0.9 * inch,
    title="Module 1: Foundations",
)
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
