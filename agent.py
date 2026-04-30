from netfree_unstrict_ssl import unstrict_ssl

unstrict_ssl()

import os

from dotenv import load_dotenv

from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

from tools import list_open_issues
from print_messages import print_messages


load_dotenv()


model = ChatGoogleGenerativeAI(
    model="gemini-3.1-pro-preview"
)

# מגדירים את פרומפט המערכת של הסוכן
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a GitHub Mentor AI. Your goal is to help junior developers find a good issue to solve in open-source repositories.
    
When a user provides a repository, you must:
1. Use the list_open_issues tool to get the open issues.
2. Review the issues and pick the ONE that is most suitable for a beginner (look for labels like 'good first issue', 'documentation', or issues with clear, short descriptions).
3. Recommend this issue to the user, explaining:
   - What the issue is about.
   - Why it's a good fit for a beginner.
   - 2-3 actionable steps or recommendations on how they should approach solving it.
   
Be encouraging, clear, and educational."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# יצירת הסוכן עם הכלים החדשים
agent = create_tool_calling_agent(model, [list_open_issues], prompt)

# AgentExecutor הוא זה שמריץ את הסוכן בפועל ומאפשר לנו לראות את שלבי הביניים (verbose=True)
agent_executor = AgentExecutor(agent=agent, tools=[list_open_issues], verbose=True)

def run_agent(user_input: str):
    result = agent_executor.invoke({"input": user_input})
    return result.get("output") or result
from netfree_unstrict_ssl import unstrict_ssl
unstrict_ssl()
import os
from dotenv import load_dotenv
from langchain.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from tools import list_open_issues
from print_messages import print_messages

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.1-pro-preview"
)

# הגדרת ה-Prompt והנחיות העבודה של המנטור
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a GitHub Mentor AI. Your goal is to help junior developers find a good issue to solve in open-source repositories.
    
When a user provides a repository, you must:
1. Use the list_open_issues tool to get the open issues.
2. Review the issues and pick the ONE that is most suitable for a beginner (look for labels like 'good first issue', 'documentation', or issues with clear, short descriptions).
3. Recommend this issue to the user, explaining:
   - What the issue is about.
   - Why it's a good fit for a beginner.
   - 2-3 actionable steps or recommendations on how they should approach solving it.
   
Be encouraging, clear, and educational."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# יצירת הסוכן עם הכלים החדשים
agent = create_tool_calling_agent(model, [list_open_issues], prompt)

# AgentExecutor הוא זה שמריץ את הסוכן בפועל ומאפשר לנו לראות את שלבי הביניים (verbose=True)
agent_executor = AgentExecutor(agent=agent, tools=[list_open_issues], verbose=True)

def run_agent(user_input: str):
    result = agent_executor.invoke({"input": user_input})
    return result["output"]