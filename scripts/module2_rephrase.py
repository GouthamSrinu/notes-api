from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from app.core.config import get_settings

#so basically we are writing a pipeline using langchain which has multiple
#stations(on an assembly line) which are interchangable and reusable if needed


#this just loads our environment variables.
settings = get_settings()


#this is basically a model, we do not invoke it anywhere just yet, This one
#is basically to tell where to send the request, with what key/auth token
#and which model to use, similar to the one we did in the previous module 
#using direct openai calls
model = ChatOpenAI(
    base_url=settings.ai_server_base_url,
    api_key=settings.ai_server_api_key,
    model="qwen2.5-agent"
)


#basically a chat prompt template with the ability to paste in real variables/values
#making it more interactable and reusable, these values get filled when we invoke this
#as a part of the chain(assembly line), this also contains a list of role/content pairs
#for user/system like what we saw.
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You rephrase notes to be clearer and more concise, without "
            "changing their meaning. Reply with only the rephrase text --"
            "no preamble, no explanation."
        ),
        ("user","{note_text}")
    ]
)


#basically when the model responds, it responds with an object which has a lot of 
#metadata, so everytime we have to call the .content, using the parser we directly get
#the text
parser = StrOutputParser()



#this is the line that is putting everything together. This will allow us to chain together
#the stations, The | is an overloaded operation which is basically piping together these stations
#the prompt is loaded with note_Text and sent into the model, model's runs an it's response is
#routed into the parser, Parser gives the output.
chain = prompt | model | parser

if __name__ =="__main__":
    note_text = (
        "so basically what happened is the meeting got moved to thursday "
        "instead of wednesday because sarah is out and also we need to "
        "figure out the budget thing before the meeting happens"
        )
    result = chain.invoke({"note_text":note_text})
    print(result)