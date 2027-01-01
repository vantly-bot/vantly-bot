import json
from typing import Dict, Any, List
from app.services.ai.client import client
from .prompts import(
    research_planning_prompt, 
    search_summary_prompt, 
    credibility_check_prompt,
    evidence_extraction_prompt
)
from app.core.logging import logger

async def ai_planning_response(
    original_query: str, 
    lang: str, 
    scope: str, 
    depth: str
) -> Dict[str, Any] | None:
    response = await client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {
                "role": "system", 
                "content": research_planning_prompt
            },
            {
                "role": "user", 
                "content": f"""
                Original Query: {original_query}
                Research Language: {lang}
                Research Scope: {scope}
                Research Depth: {depth}
                """
            }
        ],
        response_format={"type": "json_object"},
        stream=False
    )
    
    try:
        res_data = json.loads(response.choices[0].message.content)
        if isinstance(res_data, dict):
            if set(["objective", "questions", "queries"]) == res_data.keys():
                if not isinstance(res_data["objective"], str):
                    return
                elif not all([isinstance(item, str) for item in res_data["questions"]]):
                    return
                elif not all([isinstance(item, str) for item in res_data["queries"]]):
                    return
                return res_data
        
    except json.JSONDecodeError as err:
        logger.exception("Error Deserializing LLM Response: %s", err) 
        return

async def summarize_search(content: str) -> str:
    response = await client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {
                "role": "system", 
                "content": search_summary_prompt
            },
            {
                "role": "user", 
                "content": content
            }
        ],
        response_format={"type": "text"},
        stream=False
    )
    try:    
        return response.choices[0].message.content
    except Exception:
        logger.exception("Error Retrieving Summary for Content.")

async def credibility_check(
    title: str,
    url: str,
    provider: str,
    content: str,
    relevance_score: int | None = None
) -> Dict[str, str | int] | None:
    response = await client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {
                "role": "system", 
                "content": credibility_check_prompt
            },
            {
                "role": "user",
                "content": f"""
                Source Title: {title}
                Source URL: {url}
                Source Provider: {provider}
                Source Content: {content}
                Relevance Score: {relevance_score}
                """
            }
        ],
        response_format={"type": "json_object"},
        stream=False
    )
    
    try:
        res_data = json.loads(response.choices[0].message.content)
        return res_data
    except json.JSONDecodeError as err:
        logger.exception("Error Deserializing LLM Response: %s", err) 
        return
    except Exception:
        logger.exception("Error Retrieving Credibility score for Content.")


async def evidence_extractor(
    original_query: str,
    objective: str,
    questions: str,
    title: str,
    url: str,
    summary: str,    
    content: str | None = None
) -> Dict[str, Any]:
    response = await client.chat.completions.create(
        model="openai/gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": evidence_extraction_prompt
            },
            {
                "role": "user",
                "content": f"""
                ORIGINAL_QUERY: {original_query}
                RESEARCH_OBJECTIVE: {objective}
                RESEARCH_QUESTIONS: {questions}
                SOURCE_TITLE: {title}
                SOURCE_URL: {url}
                SOURCE_SUMMARY: {summary}
                SOURCE_CONTENT: {content}
                """
            }
        ],
        stream=False,
        response_format={"type": "json_object"}
    )
    
    try:
        res_data = json.loads(response.choices[0].message.content)
        return res_data
    except json.JSONDecodeError as err:
        logger.exception("Error Deserializing LLM Response: %s", err) 
        return
    except Exception:
        logger.exception("Error Retrieving Evidence Extracts from Contents.")