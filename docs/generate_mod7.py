"""One-off script to generate docs/mod-7-langflow.pdf.

Not part of the app -- run manually whenever the Module 7 writeup needs
regenerating:
    python docs/generate_mod7.py
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Paragraph, Spacer

from _pdf_common import body, build_doc, code_block, draw_arrow, draw_box, h1, h2, linear_pipeline_diagram, subtitle_style, title_style

OUTPUT_PATH = Path(__file__).parent / "mod-7-langflow.pdf"


def rag_assembly_diagram() -> Drawing:
    """The three inputs converging on the Prompt Template, then out through the
    model and back into stored memory -- the actual shape of the exported flow's
    generation half."""
    d = Drawing(460, 260)
    context_box = (10, 210, 130, 34)
    question_box = (165, 210, 130, 34)
    memory_box = (320, 210, 130, 34)
    prompt_box = (155, 130, 150, 34)
    model_box = (155, 70, 150, 34)
    output_box = (155, 10, 150, 34)
    store_box = (330, 10, 120, 34)

    draw_box(d, *context_box, label="context\n(PGVector search\n+ Parser)")
    draw_box(d, *question_box, label="question\n(Chat Input)")
    draw_box(d, *memory_box, label="memory\n(Memory: Retrieve)")
    draw_box(d, *prompt_box, label="Prompt Template")
    draw_box(d, *model_box, label="Groq\n(llama-3.3-70b)")
    draw_box(d, *output_box, label="Chat Output")
    draw_box(d, *store_box, label="Memory: Store")

    draw_arrow(d, context_box[0] + 65, context_box[1], prompt_box[0] + 20, prompt_box[1] + prompt_box[3])
    draw_arrow(d, question_box[0] + 65, question_box[1], prompt_box[0] + 75, prompt_box[1] + prompt_box[3])
    draw_arrow(d, memory_box[0] + 65, memory_box[1], prompt_box[0] + 130, prompt_box[1] + prompt_box[3])
    draw_arrow(d, prompt_box[0] + 75, prompt_box[1], model_box[0] + 75, model_box[1] + model_box[3])
    draw_arrow(d, model_box[0] + 75, model_box[1], output_box[0] + 75, output_box[1] + output_box[3])
    draw_arrow(d, output_box[0] + output_box[2], output_box[1] + 17, store_box[0], store_box[1] + 17)
    return d


story = []

story.append(Paragraph("Module 7: Langflow", title_style))
story.append(
    Paragraph(
        "Recreating chains, a full RAG pipeline, and an Agent+Tools setup as visual, "
        "connected nodes -- with the goal of recognizing each node as something "
        "already built in code across Modules 1-6, rather than a new black box.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Every prior module was a Python script. Langflow is a visual, node-based "
        "builder for the same underlying concepts -- a 'prompt' node, a 'model' node, "
        "wired together with connector lines instead of the <font face='Courier'>|</"
        "font> operator. Placed last in this curriculum deliberately: every node "
        "dragged onto the canvas maps onto something already built by hand, so the UI "
        "reads as 'oh, that's just this, with boxes instead of code' rather than a "
        "genuinely new thing to learn from scratch.",
        body,
    )
)
story.append(
    Paragraph(
        "Langflow runs as its own standalone web application (a separate server + "
        "browser UI), not a library imported into a script -- so it was installed "
        "isolated from <font face='Courier'>notes-api</font>'s own venv, via "
        "<font face='Courier'>uv tool install langflow</font> (after an initial attempt "
        "with plain <font face='Courier'>pipx</font> took over 25 minutes to resolve "
        "dependencies on this network -- <font face='Courier'>uv</font>'s Rust-based "
        "resolver did the same install in under 8 seconds once tried).",
        body,
    )
)

story.append(Paragraph("Rebuilding Module 2's chain as nodes", h1))
story.append(
    Paragraph(
        "First exercise: recreate the <font face='Courier'>prompt | model | parser</"
        "font> rephrase chain from Module 2 using four connected nodes -- "
        "<font face='Courier'>Chat Input -> Prompt Template -> Language Model -> Chat "
        "Output</font>. <font face='Courier'>Prompt Template</font> only grows an input "
        "handle for a variable once <font face='Courier'>{variable_name}</font> is "
        "actually typed into its template box -- schemas here are declared explicitly, "
        "not auto-derived from a docstring the way Module 6's <font face='Courier'>"
        "@mcp.tool()</font> worked. <font face='Courier'>Language Model</font> is the "
        "node equivalent of <font face='Courier'>ChatOpenAI(...)</font> -- pointed at the "
        "same LiteLLM server via its 'OpenAI' provider option (base URL + API key + "
        "model name), the same 'any OpenAI-API-shaped endpoint' pattern used everywhere "
        "since Module 1.",
        body,
    )
)

story.append(Paragraph("Exploring Agent + Tools (and a real, unresolved platform quirk)", h1))
story.append(
    Paragraph(
        "Second exercise: Langflow's <font face='Courier'>Agent</font> component is the "
        "node-based version of Module 6's <font face='Courier'>create_agent(model, "
        "tools)</font> -- same loop, same idea, a model deciding whether to call a "
        "connected tool. A custom Python component (querying the notes table directly "
        "via SQLAlchemy, with 'Tool Mode' enabled on its <font face='Courier'>limit</"
        "font> input) was built and wired into the Agent's <font face='Courier'>Tools</"
        "font> handle -- confirmed, by reading Langflow's own source directly "
        "(<font face='Courier'>lfx/base/tools/component_tool.py</font>), that the "
        "generated tool schema was completely correct and that the Agent could reliably "
        "decide to call it with the right arguments.",
        body,
    )
)
story.append(
    Paragraph(
        "What never got fully resolved: across repeated identical test runs, the same "
        "setup showed three genuinely different behaviors -- a real database-driver "
        "error, a model writing fake tool-call-shaped text with an empty structured "
        "<font face='Courier'>tool_calls</font> field, and once a literal placeholder "
        "fixture string. Two real platform gaps were found and fixed along the way (a "
        "missing <font face='Courier'>psycopg</font> driver in Langflow's isolated "
        "environment; two silently-enabled default tools -- <font face='Courier'>"
        "Current Date</font> and <font face='Courier'>Calculator</font> -- inflating the "
        "model's tool choices beyond what was intended). But the run-to-run "
        "inconsistency itself, even after both fixes, pointed at something upstream of "
        "any single setting -- plausibly the small local models' well-documented "
        "unreliability at this exact skill (Module 1 and Module 6 both already "
        "demonstrated this independently), compounded by Langflow's Agent mandating "
        "streaming responses in a way our own hand-written client scripts never did. "
        "Rather than keep chasing a moving target, this exercise was deliberately left "
        "as a documented, inconclusive finding -- the mechanism was proven correct; the "
        "model's reliability on this exact path was not.",
        body,
    )
)

story.append(Paragraph("A complete RAG pipeline: PGVector ingestion", h1))
story.append(
    Paragraph(
        "The module's main deliverable: a full retrieval-augmented-generation flow "
        "using Postgres's own vector extension (pgvector) -- addressing the "
        "originally-planned 'RAG via pgvector' item directly, using a sample PDF rather "
        "than the real notes table, on the same Neon Postgres database already backing "
        "the app.",
        body,
    )
)
story.append(
    linear_pipeline_diagram(
        ["File\n(PDF, chunk parser)", "Split Text\n(chunk_size=1000)", "Type Convert\n(-> Message)", "Operations\n(Text -> DataFrame)", "PGVector\n(ingest, table='yt-learn')"],
        height=64,
    )
)
story.append(
    Paragraph(
        "<b>A real, confirmed component bug, found by reading the actual installed "
        "source rather than guessing:</b> <font face='Courier'>Split Text</font>'s "
        "output is typed <font face='Courier'>Table</font>. <font face='Courier'>"
        "PGVector</font>'s own ingestion code "
        "(<font face='Courier'>_prepare_ingest_data</font>) only explicitly converts a "
        "<font face='Courier'>DataFrame</font> into proper documents -- anything else, "
        "including a <font face='Courier'>Table</font>, falls through an "
        "<font face='Courier'>else</font> branch and gets passed through completely "
        "unconverted:",
        body,
    )
)
story.append(
    code_block(
        "def _prepare_ingest_data(self) -> list[Any]:\n"
        '    """Prepares ingest_data by converting DataFrame to Data if needed."""\n'
        "    ...\n"
        "    for _input in ingest_data:\n"
        "        if isinstance(_input, DataFrame):\n"
        "            result.extend(_input.to_data_list())\n"
        "        else:\n"
        "            result.append(_input)   # Table falls here, unconverted"
    )
)
story.append(
    Paragraph(
        "Symptom: the flow appeared to run successfully, and even created a real "
        "collection row in Postgres -- but zero embeddings were ever actually written, "
        "with no obvious error pointing at the real cause. The fix: insert a "
        "<font face='Courier'>Type Convert</font> node (Table -> Message) followed by "
        "an <font face='Courier'>Operations</font> node running its 'Text to DataFrame' "
        "operation, producing a genuine <font face='Courier'>DataFrame</font> the "
        "existing code already knew how to handle correctly -- confirmed afterward by "
        "querying <font face='Courier'>langchain_pg_embedding</font> directly in Neon "
        "and seeing a real, non-zero row count.",
        body,
    )
)

story.append(Paragraph("The retrieval + generation half", h1))
story.append(
    Paragraph(
        "Same store, used the other way: the chat-facing part of the flow embeds the "
        "incoming question via a second <font face='Courier'>PGVector</font> node "
        "(pointed at the same <font face='Courier'>yt-learn</font> collection, "
        "<font face='Courier'>Search Query</font> wired instead of "
        "<font face='Courier'>Ingest Data</font>), formats the results with a "
        "<font face='Courier'>Parser</font> node (Stringify mode, pattern "
        "<font face='Courier'>\"Text: {text}\"</font>), and combines that alongside the "
        "raw question and retrieved chat memory into one <font face='Courier'>Prompt "
        "Template</font> -- the same 'context + question -> answer' shape as Module 5's "
        "<font face='Courier'>answer_chain</font>, just with three inputs converging "
        "instead of two.",
        body,
    )
)
story.append(rag_assembly_diagram())
story.append(
    Paragraph(
        "The model here is <font face='Courier'>llama-3.3-70b-versatile</font> via "
        "Groq's hosted API -- not one of the small local models used everywhere else in "
        "this curriculum. That choice mattered in practice: a 70B hosted model handled "
        "this multi-input prompt reliably where the earlier Agent+Tools exercise, on "
        "small local models, did not -- a live example of Module 1's own conclusion that "
        "production systems often reserve a more capable model specifically for the "
        "step that has to reason correctly.",
        body,
    )
)
story.append(
    Paragraph(
        "The <font face='Courier'>Memory</font> nodes (Retrieve feeding the prompt, "
        "Store capturing each new turn afterward) add persistent chat history across "
        "turns -- a feature beyond Module 5's original scope, picked up naturally once "
        "building this same shape as UI nodes rather than a one-shot script.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "Every Langflow node maps onto something already built by hand in Modules 1-6 -- "
    "Prompt Template/Language Model to prompt|model, Agent to create_agent(model, tools), "
    "PGVector's two roles (Ingest Data vs Search Query) to Module 5's embed-and-store vs. "
    "embed-and-search split.",
    "uv is meaningfully faster than pipx/pip for installing a large standalone tool -- worth "
    "reaching for first, not as a fallback, when a plain pip install is taking unreasonably long.",
    "Confirming a tool's generated schema is correct (by reading the actual invocation code, "
    "not assuming) is possible and worthwhile even inside a no-code platform -- the mechanism "
    "and the model's reliability at using it are two separate things to verify independently.",
    "A visually-successful flow run (no red error banner) doesn't guarantee real data was "
    "written -- the PGVector ingestion bug produced a real collection row with zero actual "
    "embeddings and no obvious error; checking the underlying database directly settled it.",
    "Type mismatches between connected nodes aren't always caught by Langflow's own "
    "connection-compatibility filter -- Table was an allowed connection into a field that only "
    "actually knew how to handle DataFrame, silently passing through unconverted instead of "
    "raising an error at wiring time.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 7: Langflow")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
