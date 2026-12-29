import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, 
    CommandHandler, 
    ContextTypes, 
    MessageHandler,
    filters
)
from env import TELEGRAM_BOT_TOKEN, GEMINI_API_KEY
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict

os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY

class AgentState(TypedDict):
    user_query : str
    messages : list

def create_workflow(): 
    # 1.LLM
    model = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=GEMINI_API_KEY
    )
    
    # 2. 노드 함수들 정의 - 각 State를 인자로 받아 업데이트된 State를 반환
    def analyze_query_node(state: AgentState) -> AgentState:
        user_query = state["user_query"]
        
        system_msg = SystemMessage(
            content="""
        당신은 전문 AI 어시스턴트입니다.
        사용자의 질문에 대해 정확하고 친절한 한국어 답변을 제공하세요.
        """)
        
        return {
            "messages" : [system_msg, HumanMessage(content=user_query)],
            "user_query" : user_query
        }
        
    def gen_response_node(state: AgentState) -> AgentState:
        messages = state["messages"]
        response = model.invoke(messages)
        
        return {
            "messages": [response], 
            "user_query": state["user_query"]
        }
        
    # 3. 그래프 생성 및 구성
    workflow = StateGraph(AgentState)
    
    # 4. 노드 추가
    workflow.add_node("analyze_query_node", analyze_query_node)
    workflow.add_node("gen_response_node", gen_response_node)

    # 5. 엣지 추가
    workflow.add_edge(START, "analyze_query_node")
    workflow.add_edge("analyze_query_node", "gen_response_node")
    workflow.add_edge("gen_response_node", END)
    
    # 6. 그래프 컴파일
    return workflow.compile()

class ChatBot:
    def __init__(self):
        self.workflow = create_workflow()
        
    def process_message(self, user_message: str) -> str:
        initial_state: AgentState = {
            "messages" : [],
            "user_query" : user_message
        }
        
        result = self.workflow.invoke(initial_state)
        messages = result["messages"]
        content = messages[0].content
        
        if isinstance(content, list):
            final_message = "".join(
                block["text"]
                for block in content
                    if isinstance(block, dict)
                        and block.get("type") == "text"
            )   
        else:
            final_message = content
        
        return final_message

async def handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message is None or update.message.text is None:
        return
    
    user_message = update.message.text
    result = ChatBot().process_message(user_message)
    
    await update.message.reply_text(result)

app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT, handler))

app.run_polling()