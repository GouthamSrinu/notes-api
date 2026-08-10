"""One-off script to generate docs/mod-3-structured-output-agents.pdf.

Not part of the app -- run manually whenever the Module 3 writeup needs
regenerating:
    python docs/generate_mod3.py
"""

from pathlib import Path

from reportlab.platypus import Paragraph, Spacer

from _pdf_common import body, build_doc, code_block, h1, h2, linear_pipeline_diagram, subtitle_style, title_style

OUTPUT_PATH = Path(__file__).parent / "mod-3-structured-output-agents.pdf"
SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

action_items_source = (SCRIPTS_DIR / "module3_action_items.py").read_text(encoding="utf-8")
flashcards_source = (SCRIPTS_DIR / "module3_flashcards.py").read_text(encoding="utf-8")

story = []

story.append(Paragraph("Module 3: Structured-Output Agents", title_style))
story.append(
    Paragraph(
        "Extracting action items and generating flashcards from notes, using LangChain's "
        "structured-output support instead of free-form text.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Modules 1 and 2 both produced <b>free text</b> -- a rephrased sentence, a title. "
        "But real app features often need <i>data</i>, not prose: a checklist UI needs a "
        "list of task/done objects, not a paragraph describing tasks. Asking the model to "
        "just describe the output format in the prompt and hoping it complies is fragile -- "
        "any deviation breaks whatever regex or string-parsing tries to turn that text back "
        "into usable data.",
        body,
    )
)
story.append(
    Paragraph(
        "<b>Structured output</b> solves this properly: instead of describing the desired "
        "shape in prose, you give the model a strict schema up front using <b>Pydantic</b> "
        "-- the same <font face='Courier'>BaseModel</font> class already used throughout "
        "<font face='Courier'>notes-api/app/schemas/</font> for FastAPI request/response "
        "validation. Same tool, different job: there it validates HTTP payloads, here it "
        "defines what shape the <i>model's</i> output must take.",
        body,
    )
)
story.append(
    Paragraph(
        "The chain shape changes accordingly: instead of "
        "<font face='Courier'>prompt | model | parser</font> (three stations), it becomes "
        "<font face='Courier'>prompt | model.with_structured_output(Schema)</font> -- two "
        "stations. <font face='Courier'>with_structured_output(...)</font> wraps the model "
        "so that whatever comes back is forced/parsed into an actual instance of the given "
        "Pydantic class -- no separate parser needed, since the parsing now happens inside "
        "that wrapped model station.",
        body,
    )
)
story.append(Paragraph("Before (Module 2)", subtitle_style))
story.append(linear_pipeline_diagram(["prompt", "model", "parser\n(.content -> str)"]))
story.append(Spacer(1, 4))
story.append(Paragraph("After (this module)", subtitle_style))
story.append(linear_pipeline_diagram(["prompt", "model.with_structured_\noutput(Schema)", "Schema instance\n(typed object)"]))
story.append(
    Paragraph(
        "Under the hood, <font face='Courier'>with_structured_output(...)</font> isn't "
        "magic parsing of free text -- for a provider like OpenAI/LiteLLM, it typically "
        "works by describing the Pydantic schema to the model as if it were a <i>tool</i> "
        "the model must call (the same tool-calling mechanism built by hand in Module 1), "
        "then reading the arguments of that forced tool call back out as the schema "
        "instance. So structured output and tool-calling aren't two unrelated features -- "
        "structured output is tool-calling used in a specific, constrained way: 'you must "
        "call this one \"tool\" (really just my schema) and nothing else.'",
        body,
    )
)

story.append(Paragraph("Task 1: Extract Action Items", h1))
story.append(
    Paragraph(
        "Given a note's raw text, pull out only the genuinely actionable tasks, ignoring "
        "commentary and background chatter. Uses a wrapper model "
        "(<font face='Courier'>ActionItemList</font>) holding a list of "
        "<font face='Courier'>ActionItem</font> -- structured-output schemas generally need "
        "one root object to fill in, not a bare list floating at the top level.",
        body,
    )
)
story.append(Paragraph("scripts/module3_action_items.py", h2))
story.append(code_block(action_items_source))
story.append(
    Paragraph(
        "<b>Result:</b> given a note mixing two real tasks with unrelated commentary ('Had a "
        "good chat with the team today... Also really enjoyed the coffee this morning'), the "
        "chain correctly extracted only the two actionable items:",
        body,
    )
)
story.append(
    code_block(
        "- Send the budget report to Sarah by Friday. (done: False)\n"
        "- Book the conference room for Monday's review. (done: False)"
    )
)
story.append(
    Paragraph(
        "The commentary sentences were correctly ignored, not misread as tasks -- a real "
        "test of whether the model extracts <i>actionable items</i> rather than just "
        "splitting the note into sentences.",
        body,
    )
)

story.append(Paragraph("Task 2: Generate Flashcards", h1))
story.append(
    Paragraph(
        "Same overall shape, different schema: a <font face='Courier'>Flashcard</font> "
        "model (<font face='Courier'>question</font>/<font face='Courier'>answer</font>) "
        "wrapped in a <font face='Courier'>FlashcardList</font>, generated from a longer "
        "factual passage.",
        body,
    )
)
story.append(Paragraph("scripts/module3_flashcards.py", h2))
story.append(code_block(flashcards_source))
story.append(
    Paragraph(
        "<b>Result:</b> given a paragraph about bee biology and social structure, the chain "
        "generated 8 well-formed question/answer pairs covering distinct facts from the "
        "passage (the clade name, caste roles, the waggle dance, pollen baskets, etc.) with "
        "no duplicates or fabricated details:",
        body,
    )
)
story.append(
    code_block(
        "- What is the name of the clade to which bees belong? (answer: Anthophila)\n"
        "- What do bees play a critical role in? (answer: Global pollination)\n"
        "- Who is responsible for reproduction in a bee colony? (answer: The queen bee)\n"
        "- How many worker bees are typically found in a colony? (answer: Thousands)\n"
        "- What is the role of drones in the hive? (answer: Mating with the queen)\n"
        "- What dance do forager bees use to communicate food location? (answer: Waggle dance)\n"
        "- Which method do bees use to share food-source info besides the waggle dance? "
        "(answer: Chemical pheromones)\n"
        "- What special anatomical feature helps bees collect pollen? "
        "(answer: Pollen baskets on hind legs)"
    )
)

story.append(Paragraph("A real bug worth remembering: iterating a Pydantic model directly", h1))
story.append(
    Paragraph(
        "While building the flashcards script, <font face='Courier'>for item in resultset:</"
        "font> (iterating the <font face='Courier'>FlashcardList</font> object itself, "
        "instead of <font face='Courier'>resultset.items</font>) produced "
        "<font face='Courier'>AttributeError: 'tuple' object has no attribute 'question'</"
        "font>. The cause: Pydantic's <font face='Courier'>BaseModel</font> defines its own "
        "<font face='Courier'>__iter__</font>, so iterating a model directly yields "
        "<font face='Courier'>(field_name, field_value)</font> tuples -- dict-like behavior "
        "-- rather than raising an error immediately. Since "
        "<font face='Courier'>FlashcardList</font> has exactly one field, the loop ran "
        "exactly once, handing back the single tuple "
        "<font face='Courier'>(\"items\", [Flashcard(...), ...])</font> -- not a list of "
        "flashcards at all. The fix was one word: iterate "
        "<font face='Courier'>resultset.items</font>, the actual list field, instead of "
        "<font face='Courier'>resultset</font> itself.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "Structured output replaces 'describe the format in the prompt and hope' with an actual schema (Pydantic BaseModel) the API enforces -- the same BaseModel already used for FastAPI request/response validation elsewhere in this project.",
    "The chain shape changes: prompt | model.with_structured_output(Schema) replaces prompt | model | parser -- the parser station disappears because parsing now happens inside the wrapped model.",
    "Structured-output schemas need one root object (a wrapper model with a list field), not a bare list at the top level.",
    "chain.invoke(...) returns an actual instance of your Pydantic class, not a string or raw response object -- access its fields like normal Python attributes.",
    "Pydantic's BaseModel supports dict-like iteration (yielding (field_name, value) tuples) -- iterating a model instance directly instead of its list field is a real, easy-to-hit bug, not just a hypothetical one.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 3: Structured-Output Agents")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
