"""One-off script to generate docs/mod-2-langchain-direct-prompt-agents.pdf.

Not part of the app -- run manually whenever the Module 2 writeup needs
regenerating:
    python docs/generate_mod2.py
"""

from pathlib import Path

from reportlab.platypus import Paragraph

from _pdf_common import body, build_doc, code_block, h1, h2, linear_pipeline_diagram, subtitle_style, title_style

OUTPUT_PATH = Path(__file__).parent / "mod-2-langchain-direct-prompt-agents.pdf"
SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

rephrase_source = (SCRIPTS_DIR / "module2_rephrase.py").read_text(encoding="utf-8")
expand_contract_source = (SCRIPTS_DIR / "module2_expand_contract.py").read_text(encoding="utf-8")
auto_title_source = (SCRIPTS_DIR / "module2_auto_title.py").read_text(encoding="utf-8")

story = []

story.append(Paragraph("Module 2: Direct-Prompt Agents in LangChain", title_style))
story.append(
    Paragraph(
        "Rephrasing, expanding/contracting, and auto-titling notes using LangChain's "
        "prompt-template and chain-composition primitives.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Module 1 built a raw API call and a tool-calling loop by hand. This module "
        "introduces <b>LangChain</b>, a framework that wraps those same primitives in "
        "reusable pieces: <b>prompt templates</b> (a reusable placeholder-filled prompt, "
        "instead of hand-writing a new f-string every call) and <b>chains</b>, composed "
        "with the pipe operator (<font face='Courier'>prompt | model | parser</font>) the "
        "same way Unix pipes compose commands -- each piece swappable independently. "
        "<font face='Courier'>ChatOpenAI</font>, LangChain's model wrapper, talks to any "
        "OpenAI-API-shaped endpoint, so it points at our personal AI server (Ollama + "
        "LiteLLM + ngrok, from Module 1) with no changes needed.",
        body,
    )
)
story.append(
    Paragraph(
        "The three tasks built here are deliberately <i>not</i> tool-calling agents like "
        "Module 1's loop -- no tool schema, no back-and-forth, no iteration cap. Each is a "
        "single fixed transformation: text in, text out. That's the 'direct-prompt' framing: "
        "the simplest possible LangChain usage, before Module 4 introduces the heavier "
        "orchestration (LangGraph) needed for actual multi-step agents.",
        body,
    )
)
story.append(
    Paragraph(
        "Every task below has the same three-station shape, shown once here so each task's "
        "code can be read against it rather than re-explained per task:",
        body,
    )
)
story.append(linear_pipeline_diagram(["prompt template\n({note_text}, ...)", "model\n(ChatOpenAI)", "parser\n(.content -> str)"]))
story.append(
    Paragraph(
        "The pipe operator (<font face='Courier'>|</font>) isn't Python syntax LangChain is "
        "abusing -- every piece (<font face='Courier'>prompt</font>, <font face='Courier'>"
        "model</font>, a parser) implements a common <font face='Courier'>Runnable</font> "
        "interface, and <font face='Courier'>|</font> is overloaded on that interface "
        "specifically to mean 'feed this station's output as the next station's input.' "
        "That's why any station can be swapped independently -- <font face='Courier'>model</"
        "font> could be replaced with a different provider's wrapper class entirely, and the "
        "rest of the chain wouldn't need to change, since it only ever depends on the "
        "<font face='Courier'>Runnable</font> interface, not on <font face='Courier'>"
        "ChatOpenAI</font> specifically.",
        body,
    )
)

story.append(Paragraph("Task 1: Rephrase", h1))
story.append(
    Paragraph(
        "Takes a note's raw text and rephrases it to be clearer and more concise, without "
        "changing its meaning.",
        body,
    )
)
story.append(Paragraph("scripts/module2_rephrase.py", h2))
story.append(code_block(rephrase_source))
story.append(
    Paragraph(
        "<b>Result:</b> given a rambling note ('so basically what happened is the meeting "
        "got moved to thursday instead of wednesday because sarah is out...'), the chain "
        "returned: <i>\"The meeting was rescheduled to Thursday from Wednesday due to "
        "Sarah's absence, and we need to finalize the budget before the meeting.\"</i> -- "
        "clean and correctly compressed, with none of the tool-calling flakiness seen in "
        "Module 1 (no tool schema is involved here, so there's no multi-turn reasoning step "
        "for the model to get confused on).",
        body,
    )
)

story.append(Paragraph("Task 2: Expand / Contract", h1))
story.append(
    Paragraph(
        "The same LCEL shape, but the prompt template now has a second placeholder, "
        "<font face='Courier'>{direction}</font>, alongside "
        "<font face='Courier'>{note_text}</font> -- showing how a template scales to more "
        "than one variable filled in at call time. The instruction itself ('...by 50% "
        "words') and the <font face='Courier'>expand()</font>/<font face='Courier'>"
        "contract()</font> wrapper functions were written independently, reusing only the "
        "station structure from Task 1.",
        body,
    )
)
story.append(Paragraph("scripts/module2_expand_contract.py", h2))
story.append(code_block(expand_contract_source))
story.append(
    Paragraph(
        "<b>Result:</b> against 'The meeting was rescheduled to Thursday from Wednesday "
        "due to Sarah's absence, and we need to finalize the budget beforehand,' "
        "<font face='Courier'>contract()</font> returned a tighter one-sentence version "
        "(\"The meeting time changed to Thursday from Wednesday because Sarah wasn't "
        "available, and we must finish the budget first\"), while "
        "<font face='Courier'>expand()</font> added genuinely more elaboration (\"The "
        "meeting, originally scheduled for Wednesday, was shifted to Thursday because Sarah "
        "could not attend. We must ensure that the budget is finalized prior to the "
        "rescheduled date\") -- a clearer expand/contract distinction than an earlier attempt "
        "at this same task, suggesting the specific instruction wording ('by 50% words') "
        "mattered more than the underlying model's capability.",
        body,
    )
)

story.append(Paragraph("Task 3: Auto-Generate Title", h1))
story.append(
    Paragraph(
        "A common real feature (Notion/Google Docs-style auto-titling): given a note's "
        "content, generate a short (3-6 word) title. This prompt constrains output format "
        "more tightly than the previous two tasks, since a title has stricter shape "
        "requirements than free-form rephrased text.",
        body,
    )
)
story.append(Paragraph("scripts/module2_auto_title.py", h2))
story.append(code_block(auto_title_source))
story.append(
    Paragraph(
        "<b>Result:</b> given a paragraph about the origin of the term 'hat-trick' in "
        "1858 cricket, the model returned: <i>\"Hat-Trick Origin Story\"</i> -- concise, "
        "on-topic, within the requested word count, and correctly identifying the "
        "paragraph's actual subject rather than latching onto a surface detail (e.g. the "
        "cricketer's name).",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "LangChain's ChatOpenAI works against any OpenAI-compatible endpoint, including a self-hosted one, with zero code changes vs. real OpenAI.",
    "Prompt templates and the prompt | model | parser chain pattern let you reuse and compose pieces instead of hand-assembling a messages list per call.",
    "Fixed, single-shot prompt chains ('direct-prompt agents') are far more reliable on small local models than the multi-turn tool-calling loop from Module 1, since there's no multi-step reasoning for the model to get lost in.",
    "The exact wording of an instruction can meaningfully change how well a small model follows it -- worth testing and iterating on prompt phrasing empirically, not just writing it once and assuming it works.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 2: Direct-Prompt Agents in LangChain")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
