"""One-off script to generate docs/mod-4-router-graph.pdf.

Not part of the app -- run manually whenever the Module 4 writeup needs
regenerating:
    python docs/generate_mod4.py
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Paragraph

from _pdf_common import body, build_doc, code_block, draw_arrow, draw_box, h1, h2, subtitle_style, title_style


def router_graph_diagram() -> Drawing:
    """Router node fanning out to the two specialist nodes, both converging on END --
    the actual shape of this module's graph_builder wiring."""
    d = Drawing(460, 190)
    router = (175, 150, 110, 34)
    rephrase = (20, 75, 130, 34)
    action_items = (300, 75, 140, 34)
    end = (175, 10, 110, 34)

    draw_box(d, *router, label="router_node\n(classify intent)")
    draw_box(d, *rephrase, label="rephrase_node")
    draw_box(d, *action_items, label="action_items_node")
    draw_box(d, *end, label="END")

    router_bottom = (router[0] + router[2] / 2, router[1])
    draw_arrow(d, *router_bottom, rephrase[0] + rephrase[2] / 2, rephrase[1] + rephrase[3], label="intent ==\n'rephrase'")
    draw_arrow(d, *router_bottom, action_items[0] + action_items[2] / 2, action_items[1] + action_items[3], label="intent ==\n'action_items'")
    draw_arrow(d, rephrase[0] + rephrase[2] / 2, rephrase[1], end[0] + 25, end[1] + end[3])
    draw_arrow(d, action_items[0] + action_items[2] / 2, action_items[1], end[0] + end[2] - 25, end[1] + end[3])
    return d

OUTPUT_PATH = Path(__file__).parent / "mod-4-router-graph.pdf"
SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

router_source = (SCRIPTS_DIR / "module4_router.py").read_text(encoding="utf-8")

story = []

story.append(Paragraph("Module 4: Router Graph", title_style))
story.append(
    Paragraph(
        "Combining the Module 2 (rephrase) and Module 3 (action items) chains into one "
        "graph that decides which one to run, using LangGraph instead of plain Python "
        "if/else.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "So far each script has been a single chain built for one job -- rephrase a note, "
        "or extract action items from it. A real app has to pick which of those to run "
        "based on what the note actually needs, and that decision itself has to be made "
        "somehow. A plain <font face='Courier'>if/else</font> on keyword matching would be "
        "brittle -- notes don't announce their own intent in a fixed vocabulary. This "
        "module hands that decision to the model itself, and uses <b>LangGraph</b> to wire "
        "the decision and the two existing chains together into one graph.",
        body,
    )
)
story.append(
    Paragraph(
        "LangGraph models a pipeline as a graph of <b>nodes</b> (plain functions) connected "
        "by <b>edges</b>, all reading from and writing to one shared <b>state</b> object -- "
        "here a <font face='Courier'>TypedDict</font> with <font face='Courier'>note_text</"
        "font> (the input), <font face='Courier'>intent</font> (filled in by the router "
        "node), and <font face='Courier'>result</font> (filled in by whichever specialist "
        "node runs). Nodes don't call each other directly -- they only return a partial "
        "dict of state updates, and the graph itself decides what runs next.",
        body,
    )
)
story.append(
    Paragraph(
        "The routing decision reuses the same structured-output approach from Module 3: a "
        "<font face='Courier'>RouterDecision</font> Pydantic model with a "
        "<font face='Courier'>Literal[\"rephrase\", \"action_items\"]</font> field, so the "
        "model can only ever answer with one of those two exact strings -- not some close "
        "paraphrase of them that a keyword check would miss.",
        body,
    )
)

story.append(Paragraph("scripts/module4_router.py", h2))
story.append(code_block(router_source))

story.append(Paragraph("The graph's shape", h1))
story.append(router_graph_diagram())
story.append(
    Paragraph(
        "One entry point, one decision, two possible paths, both ending the same way -- "
        "the diagram is a direct picture of the <font face='Courier'>add_node</font>/"
        "<font face='Courier'>add_conditional_edges</font>/<font face='Courier'>add_edge</"
        "font> calls in the code above, not an abstraction over them.",
        body,
    )
)

story.append(Paragraph("How the graph is wired", h1))
story.append(
    Paragraph(
        "<font face='Courier'>router_node</font> is the entry point (set via "
        "<font face='Courier'>set_entry_point</font>): it invokes the classifier chain and "
        "writes the result into <font face='Courier'>intent</font>. From there, "
        "<font face='Courier'>add_conditional_edges</font> maps that intent to one of the "
        "two specialist nodes -- <font face='Courier'>rephrase_node</font> or "
        "<font face='Courier'>action_items_node</font> -- each of which is a thin wrapper "
        "that calls the <i>already-built</i> Module 2 / Module 3 chains "
        "(<font face='Courier'>rephrase_chain</font>, "
        "<font face='Courier'>action_items_chain</font>, imported directly rather than "
        "rebuilt) and writes their output into <font face='Courier'>result</font>. Both "
        "specialist nodes then edge straight to <font face='Courier'>END</font> -- there's "
        "no path back to the router, this is a one-shot classify-then-run pipeline, not a "
        "loop.",
        body,
    )
)
story.append(
    Paragraph(
        "One more mechanic worth being explicit about: nodes never mutate "
        "<font face='Courier'>NoteState</font> directly, and never return the whole state "
        "back -- <font face='Courier'>router_node</font> returns only "
        "<font face='Courier'>{\"intent\": decision.intent}</font>, not a full "
        "<font face='Courier'>NoteState</font> with <font face='Courier'>note_text</font> "
        "and <font face='Courier'>result</font> copied through. LangGraph merges that "
        "partial dict into the graph's actual shared state object key-by-key, leaving every "
        "key a node didn't mention untouched. That's why <font face='Courier'>rephrase_node</"
        "font> can still see the original <font face='Courier'>note_text</font> the router "
        "was given, several steps later, without it having been threaded through manually -- "
        "the graph holds one persistent state object across the whole run, and each node "
        "just patches the piece it's responsible for.",
        body,
    )
)

story.append(Paragraph("Result", h1))
story.append(
    Paragraph(
        "Run against the two test notes at the bottom of the script -- one full of "
        "actionable tasks buried in commentary, one just informally worded -- the router "
        "picked correctly for both, without either note ever using the words 'rephrase' or "
        "'action item':",
        body,
    )
)
story.append(
    code_block(
        "--- routed to: action_items ---\n"
        "- send the budget report to Sarah by Friday\n"
        "- book the conference room for Monday's review\n"
        "--- routed to: rephrase ---\n"
        "The meeting was rescheduled to Thursday from Wednesday due to Sarah's absence, "
        "and we need to determine the budget."
    )
)
story.append(
    Paragraph(
        "The first note ('so basically what happened is the meeting got moved to thursday "
        "instead of wednesday...') was informal narration with no explicit tasks, and got "
        "routed to <font face='Courier'>rephrase</font>. The second (a mix of small talk "
        "and two real deadlines) was routed to <font face='Courier'>action_items</font>, "
        "which then correctly pulled out just the two actionable lines and ignored the "
        "small talk -- the same extraction behavior verified back in Module 3, now reached "
        "via the router instead of being called directly.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "LangGraph structures a pipeline as nodes (plain functions) and edges over one shared "
    "state object (a TypedDict), rather than nodes calling each other directly -- each node "
    "just returns a partial dict of state updates.",
    "The routing decision is itself a structured-output call (Literal[...] Pydantic field), "
    "reusing the Module 3 pattern -- keeps the model's answer to one of an exact, closed set "
    "of strings instead of parsing free text for keywords.",
    "add_conditional_edges maps a state field (the intent the router wrote) to the next node "
    "to run -- the routing logic itself lives in the graph, not scattered if/else checks in "
    "application code.",
    "Specialist nodes are thin wrappers around already-built chains (Module 2's rephrase_chain, "
    "Module 3's action_items_chain) imported and reused as-is -- the graph composes existing "
    "chains rather than re-implementing their logic.",
    "graph_builder.compile() produces a runnable graph object with the same .invoke(...) "
    "interface as a plain chain, so calling code doesn't need to know it's a graph underneath.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 4: Router Graph")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
