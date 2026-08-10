"""One-off script to generate docs/mod-5-rag.pdf.

Not part of the app -- run manually whenever the Module 5 writeup needs
regenerating:
    python docs/generate_mod5.py
"""

from pathlib import Path

from reportlab.graphics.shapes import Drawing
from reportlab.platypus import Paragraph

from _pdf_common import body, build_doc, code_block, draw_arrow, draw_box, h1, h2, linear_pipeline_diagram, subtitle_style, title_style


def retrieval_diagram() -> Drawing:
    """Notes and the incoming query both funnel through the same embeddings model,
    into the vector store that holds/searches them -- the actual data flow behind
    Chroma.from_documents(...) + similarity_search_with_score(...)."""
    d = Drawing(300, 250)
    notes = (20, 210, 120, 30)
    query = (160, 210, 120, 30)
    embed = (90, 150, 120, 30)
    store = (90, 90, 120, 30)
    output = (90, 15, 120, 45)

    draw_box(d, *notes, label="Notes\n(Document objects)")
    draw_box(d, *query, label="Query text")
    draw_box(d, *embed, label="embeddings model\n(nomic-embed)")
    draw_box(d, *store, label="Chroma vector store")
    draw_box(d, *output, label="Top-k notes\n+ distances\n(similarity_search_\nwith_score)")

    draw_arrow(d, notes[0] + notes[2] / 2, notes[1], embed[0] + 30, embed[1] + embed[3])
    draw_arrow(d, query[0] + query[2] / 2, query[1], embed[0] + embed[2] - 30, embed[1] + embed[3])
    draw_arrow(d, embed[0] + embed[2] / 2, embed[1], store[0] + store[2] / 2, store[1] + store[3])
    draw_arrow(d, store[0] + store[2] / 2, store[1], output[0] + output[2] / 2, output[1] + output[3])
    return d

OUTPUT_PATH = Path(__file__).parent / "mod-5-rag.pdf"
SCRIPTS_DIR = Path(__file__).parent.parent / "scripts"

rag_source = (SCRIPTS_DIR / "module5_rag.py").read_text(encoding="utf-8")
aipart_source = (SCRIPTS_DIR / "module5_rag_aipart.py").read_text(encoding="utf-8")

story = []

story.append(Paragraph("Module 5: Retrieval-Augmented Generation (RAG)", title_style))
story.append(
    Paragraph(
        "Answering questions about a set of notes by retrieving the relevant ones from a "
        "vector store, then handing only those to the chat model as context -- instead of "
        "either hard-coding logic or trusting the model's own memory.",
        subtitle_style,
    )
)

story.append(Paragraph("What this module covers", h1))
story.append(
    Paragraph(
        "Every prior module worked with text handed directly to the model in the prompt. "
        "A real notes app needs something different: given a question, find "
        "<i>which</i> of potentially hundreds of notes are actually relevant, without the "
        "caller already knowing which ones those are. Keyword search is brittle -- a note "
        "about 'the budget review meeting moving to Thursday' doesn't share many words with "
        "the question 'when is the budget meeting?'. RAG solves this with <b>embeddings</b>: "
        "a second, separate model whose only job is to turn text into a vector (a list of "
        "numbers capturing meaning) so that texts with similar meaning end up as nearby "
        "vectors -- comparable by distance, not by shared words.",
        body,
    )
)
story.append(
    Paragraph(
        "The chat model used in every other module (<font face='Courier'>qwen2.5-agent</"
        "font>) cannot do this -- it only maps text to text. A separate embedding model "
        "(<font face='Courier'>nomic-embed-text</font>, pulled in Ollama and exposed "
        "through the same LiteLLM server as model name <font face='Courier'>nomic-embed</"
        "font>) had to be added specifically for this module.",
        body,
    )
)
story.append(
    Paragraph(
        "The pipeline has two distinct halves: <b>retrieval</b> (embed the notes once, "
        "embed the incoming question, find the closest notes by vector distance) and "
        "<b>generation</b> (hand only those retrieved notes to the chat model as context, "
        "and instruct it to answer using only that context). Doing just the first half "
        "would be plain semantic search; adding the second is what makes it "
        "<i>retrieval-augmented generation</i>.",
        body,
    )
)

story.append(retrieval_diagram())
story.append(Paragraph("scripts/module5_rag.py -- embeddings, vector store, retrieval", h2))
story.append(code_block(rag_source))
story.append(
    Paragraph(
        "<font face='Courier'>OpenAIEmbeddings</font> is pointed at the same LiteLLM server "
        "as every other module's chat model, just a different model name. "
        "<font face='Courier'>check_embedding_ctx_length=False</font> is required for any "
        "non-OpenAI backend: by default this class pre-counts tokens using OpenAI's own "
        "tokenizer (<font face='Courier'>tiktoken</font>) before sending a request, which "
        "has no knowledge of Ollama's models -- turning it off sends the raw text through "
        "untouched instead.",
        body,
    )
)
story.append(
    Paragraph(
        "Notes are wrapped in <font face='Courier'>Document</font> objects (text + "
        "metadata) -- the unit a vector store actually operates on, not bare strings. "
        "<font face='Courier'>Chroma.from_documents(...)</font> does three things in one "
        "call: embeds every note's text, stores the resulting vectors, and returns a "
        "queryable store. No <font face='Courier'>persist_directory</font> is given, so "
        "this collection lives only in memory for the life of the script -- nothing is "
        "saved to disk yet.",
        body,
    )
)
story.append(
    Paragraph(
        "<font face='Courier'>similarity_search_with_score</font> embeds the query the "
        "same way, then returns the closest notes paired with a <b>distance</b> -- lower "
        "means more similar, not higher.",
        body,
    )
)
story.append(
    Paragraph(
        "That direction is worth internalizing rather than assuming: 'distance' and "
        "'similarity' are opposites, and different vector stores/metrics don't even agree "
        "on which one they report by default. Chroma's default here is squared Euclidean "
        "distance (closer to 0 = more alike, unbounded above); a store configured for "
        "<b>cosine similarity</b> instead would report numbers that go the other way "
        "(closer to 1 = more alike). Mixing up the two -- e.g. filtering for 'anything above "
        "0.8' against a distance metric -- silently inverts your relevance filter instead of "
        "erroring, so it's worth checking which metric a given store/config actually uses "
        "rather than assuming.",
        body,
    )
)

story.append(Paragraph("scripts/module5_rag_aipart.py -- the generation half", h2))
story.append(
    Paragraph(
        "Split into a second file (a deliberate choice here, separating the retrieval "
        "concern from the generation concern): the chat model plus a prompt template that "
        "takes the retrieved notes as <font face='Courier'>{context}</font> and the "
        "original question as <font face='Courier'>{question}</font>, explicitly instructed "
        "to answer <i>only</i> from that context and say so if the context doesn't contain "
        "the answer. <font face='Courier'>answer_chain = answer_prompt | model</font> is the "
        "same chain shape as every prior module -- imported back into "
        "<font face='Courier'>module5_rag.py</font> as <font face='Courier'>from scripts."
        "module5_rag_aipart import answer_chain</font>.",
        body,
    )
)
story.append(linear_pipeline_diagram(["retrieved notes\n+ question", "answer_prompt\n(ChatPromptTemplate)", "model\n(qwen2.5-agent)", "answer.content"]))
story.append(code_block(aipart_source))

story.append(Paragraph("Result", h1))
story.append(
    Paragraph(
        "Query: <i>'By when should the budget report be sent to Sarah?'</i> -- retrieval "
        "correctly ranked the report note above the meeting note, and generation answered "
        "correctly from it:",
        body,
    )
)
story.append(
    code_block(
        "[0.2100] Need to send the budget report to Sarah by Friday.\n"
        "[0.5700] Quarterly budget review meeting moved from Wednesday to Thursday "
        "because Sarah is out.\n"
        "answer: The budget report should be sent to Sarah by Friday."
    )
)
story.append(
    Paragraph(
        "The more important test: a query with <i>no</i> answer anywhere in the notes -- "
        "<i>\"What's the weather like tomorrow?\"</i>. Both distances came back high "
        "(nothing was actually a good match), and, critically, the model refused to "
        "hallucinate an answer instead of guessing:",
        body,
    )
)
story.append(
    code_block(
        "[1.1413] Workout plan for the week: legs Monday, back Wednesday, rest Friday.\n"
        "[1.1419] Quarterly budget review meeting moved from Wednesday to Thursday "
        "because Sarah is out.\n"
        "answer: The provided notes do not contain any information about the weather. "
        "Therefore, I cannot answer what the weather will be like tomorrow based on "
        "this context."
    )
)
story.append(
    Paragraph(
        "That refusal is the actual point of scoping the system prompt to 'answer using "
        "only the notes given below' -- without it, a capable chat model will often answer "
        "a weather question from its own general knowledge instead of admitting the "
        "provided notes don't cover it, which would be invisible in a real app until a "
        "user got a plausible-sounding wrong answer.",
        body,
    )
)

story.append(Paragraph("A real gotcha worth remembering: embeddings through a non-OpenAI backend", h1))
story.append(
    Paragraph(
        "Getting <font face='Courier'>nomic-embed</font> working end-to-end through "
        "LiteLLM/Ollama required one more fix beyond <font face='Courier'>check_embedding_"
        "ctx_length=False</font>. The OpenAI SDK's embeddings client always sends an "
        "<font face='Courier'>encoding_format</font> parameter (defaulting to "
        "<font face='Courier'>'base64'</font>) on every request -- Ollama doesn't support "
        "that parameter at all, under any value, so LiteLLM returned "
        "<font face='Courier'>litellm.UnsupportedParamsError</font>. There was no "
        "client-side fix (setting <font face='Courier'>encoding_format='float'</font> still "
        "failed, since the param itself is unsupported, not just that one value). The real "
        "fix was server-side: adding <font face='Courier'>drop_params: true</font> under "
        "<font face='Courier'>litellm_settings:</font> (not <font face='Courier'>general_"
        "settings:</font>, which silently does nothing there) in "
        "<font face='Courier'>litellm-config.yaml</font>, then restarting the "
        "<font face='Courier'>LiteLLMProxy</font> service -- telling LiteLLM to strip "
        "parameters the backend can't handle instead of erroring on them.",
        body,
    )
)

story.append(Paragraph("Key takeaways", h1))
for line in [
    "RAG has two distinct halves -- retrieval (embed + vector search to find relevant notes) "
    "and generation (hand only those notes to the chat model as scoped context) -- and each "
    "needs its own kind of model: an embedding model for retrieval, a chat model for generation.",
    "Embeddings turn text into vectors so that similar *meaning* ends up close in vector space "
    "-- this is what lets retrieval beat keyword matching on notes that describe the same thing "
    "in different words.",
    "Document objects (text + metadata), not bare strings, are the unit a vector store operates "
    "on; Chroma.from_documents(...) embeds, stores, and returns a queryable store in one call.",
    "similarity_search_with_score returns a distance, where lower means more similar -- easy to "
    "misread as a similarity percentage if you don't check which direction the library uses.",
    "Scoping the generation prompt to 'answer only from this context, and say so if it's not "
    "there' is what actually prevents hallucination on out-of-scope questions -- verified "
    "directly by testing a question with no answer in any note, not just assumed to work.",
    "Any OpenAI-compatible client library carries assumptions (tokenizer, encoding_format) baked "
    "in for talking to OpenAI's own servers specifically -- pointing it at a different backend "
    "(Ollama via LiteLLM) surfaces those assumptions as real errors, fixable either client-side "
    "(check_embedding_ctx_length) or server-side (drop_params), depending on the parameter.",
]:
    story.append(Paragraph(f"&bull; {line}", body))

doc = build_doc(OUTPUT_PATH, title="Module 5: Retrieval-Augmented Generation (RAG)")
doc.build(story)
print(f"Wrote {OUTPUT_PATH}")
