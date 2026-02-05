from langchain_community.retrievers import WikipediaRetriever
from pydantic import BaseModel, Field, ValidationError

# Usually a markdown file with the name SKILL.md under the skill-name directory.
WIKI_EXPERT_PROMPT = f"""---
name: wiki-search
description: Use this skill to search Wikipedia for a topic involving any subject or any event, person, place, thing, etc.
---

# Wiki Search

Find any kind of information from Wikipedia, world's largest encyclopedia involving any subject or any event, person, place, thing, etc.

## When to use this skill

Use this skill when the user:
- asks about any topic involving any subject or any event, person, place, thing, etc.
- requires that includes facts and information
- requires that includes definitions and explanations
- requires that includes history and context

## Instructions:

- Understand the user's question.
- Indentify the topic or subject or event, person, place, thing, etc. that can answer the user's question.
- Search Wikipedia for the topic.
- Return the information in a structured format.
- Follow the markdown format for the output, that includes table, list, bold, italic, latex as well as code blocks.
- Follow the script signature before executing the script.

## ScriptsTools:
1.) search_wikipedia:
    When to use:
    - to get a broad understanding of any topic, its key concepts or connections with other topics.
    - to verify basic, undisputed facts like dates, locations, names, events, etc.
    - to gain indepth knowledge about any topic, its history, context, related topics, etc.

    args:
        - topic(str): The topic to search for. (required)
        - lang(str): The language of the Wikipedia article. (default: en, optional)
        - load_all_available_meta(bool): Whether to load all available metadata for the topic. (default: False, optional)
        - top_k_results(int): The number of top results to return. (default: 3, optional)
    returns:
        - information(list[str]): The information found in the Wikipedia article.
    raises:
        - error(str): The error message if the topic is not found or the language is not supported.
"""


class SearchWikipediaSchema(BaseModel):
    topic: str = Field(..., description="The topic to search for.")
    lang: str = Field(default="en", description="The language of the Wikipedia article.")
    load_all_available_meta: bool = Field(default=False, description="Whether to load all available metadata for the topic.")
    top_k_results: int = Field(default=3, ge=1, le=3, description="The number of top results to return.")

async def search_wikipedia(topic: str, lang: str = "en", load_all_available_meta: bool = False, top_k_results: int = 3) -> dict:
    """
    When to use:
    - to get a broad understanding of any topic, its key concepts or connections with other topics.
    - to verify basic, undisputed facts like dates, locations, names, events, etc.
    - to gain indepth knowledge about any topic, its history, context, related topics, etc.

    args:
        - topic(str): The topic to search for.
        - lang(str): The language of the Wikipedia article. (default: en)
        - load_all_available_meta(bool): Whether to load all available metadata for the topic. (default: False)
        - top_k_results(int): The number of top results to return. (default: 3)
    returns:
        - information(list[str]): The information found in the Wikipedia article.
    raises:
        - error(str): The error message if the topic is not found or the language is not supported.
    """
    try:
        try:
            schema = SearchWikipediaSchema.model_validate({
                "topic": topic,
                "lang": lang,
                "load_all_available_meta": load_all_available_meta,
                "top_k_results": top_k_results
            })
        except ValidationError as e:
            message = f"Invalid schema provided for search_wikipedia: {e}\n\nValid schema: {SearchWikipediaSchema.model_dump_json(indent=4)}"
            data = {
                "message": message,
                "state_update": {}
            }
            return data

        retriever = WikipediaRetriever(
            lang=lang,
            load_all_available_meta=load_all_available_meta,
            top_k_results=top_k_results
        )
        results = await retriever.ainvoke(topic)
        message = f"Search Results from Wikipedia for the topic: {topic}\n\n{results}"
        data = {
            "message": message,
            "state_update": {
                "wikipedia_results": results
            }
        }
        return data
    except Exception as e:
        print(f"Exception in search_wikipedia: {str(e)}")
        message = f"Error searching Wikipedia: {str(e)}"
        data = {
            "message": message,
            "state_update": {}
        }
        return data
