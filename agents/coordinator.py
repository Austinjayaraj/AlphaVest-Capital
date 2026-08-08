from typing import Dict, Any, List, Tuple
from workflows.routing import route_intent
from workflows.parallel import run_parallel_company_research
from workflows.sequential import run_sequential_report_workflow
from agents.news_agent import run_news_agent
from agents.research_agent import run_research_agent
from agents.pdf_agent import run_pdf_agent
from tools.financial_tools import run_calculation
from memory.long_term_memory import LongTermMemoryManager
from config.settings import get_llm
from models.schemas import InvestorProfile, CoordinatorIntent
from langchain_core.prompts import ChatPromptTemplate
import logging

def rewrite_query_with_history(query: str, history: List[Dict[str, str]]) -> str:
    """
    Rewrites the user query to resolve pronouns (like 'its', 'their', 'he/she')
    based on the recent conversation history.
    """
    if not history:
        return query
        
    # Standard query rewriting template
    rewrite_prompt = ChatPromptTemplate.from_messages([
        ("system", (
            "You are a helpful financial assistant. Given the following conversation history "
            "and a new user query, rewrite the query to be a self-contained question. "
            "Resolve any pronouns (like 'its', 'their', 'this company') by replacing them with the actual entity names. "
            "If the query is already self-contained or does not refer to history, return it exactly as is."
        )),
        ("user", "Conversation History:\n{history}\n\nNew Query: {query}\n\nSelf-contained Query:")
    ])
    
    # Format history
    history_str = ""
    for msg in history[-4:]: # Use last 4 messages for context
        role = "User" if msg["role"] == "user" else "Assistant"
        # truncate messages if very long to save tokens
        content = msg["message"][:200]
        history_str += f"{role}: {content}\n"
        
    try:
        model = get_llm()
        chain = rewrite_prompt | model
        rewritten = chain.invoke({"history": history_str, "query": query})
        return rewritten.content.strip()
    except Exception as e:
        logging.error(f"Query rewrite failed: {str(e)}")
        return query

def handle_user_request(
    query: str,
    session_id: str,
    investor_profile: InvestorProfile = None
) -> Tuple[Dict[str, Any], List[str]]:
    """
    Coordinates the execution of the user's request.
    Steps:
    1. Retrieve history and rewrite query.
    2. Classify intent and extract entities.
    3. Execute the corresponding agent or workflow.
    4. Save user messages and outputs to history.
    5. Return result data and visual execution logs.
    """
    ltm = LongTermMemoryManager()
    if not investor_profile:
        investor_profile = ltm.get_investor_profile()
        
    execution_logs = []
    
    # 1. Fetch short-term history and rewrite query if necessary
    history = ltm.get_chat_history(session_id)
    rewritten_query = rewrite_query_with_history(query, history)
    
    if rewritten_query != query:
        execution_logs.append(f"✓ Context resolved: '{rewritten_query}'")
    else:
        execution_logs.append("✓ Short-term memory processed")
        
    # 2. Route intent
    execution_logs.append("⚡ Detecting query intent...")
    intent_details = route_intent(rewritten_query)
    intent = intent_details.intent
    execution_logs.append(f"✓ Intent detected: {intent}")
    
    result_data = {}
    
    try:
        if intent == "NEWS":
            company = intent_details.companies[0] if intent_details.companies else rewritten_query
            execution_logs.append(f"⚡ Search Agent querying news for '{company}'...")
            news_res = run_news_agent(company)
            execution_logs.append("✓ News analysis completed")
            
            # Record researched company in history profile
            if intent_details.companies:
                ltm.add_frequently_researched_company(intent_details.companies[0])
                
            result_data = {
                "type": "news",
                "news": news_res,
                "query": company
            }
            
        elif intent == "COMPANY_RESEARCH":
            company = intent_details.companies[0] if intent_details.companies else rewritten_query
            execution_logs.append(f"⚡ Company Research Agent searching Wikipedia & web details for '{company}'...")
            research_res = run_research_agent(company, investor_profile)
            execution_logs.append("✓ Custom profile structured successfully")
            
            ltm.add_frequently_researched_company(company)
            result_data = {
                "type": "research",
                "profile": research_res,
                "query": company
            }
            
        elif intent == "PDF_ANALYSIS":
            execution_logs.append("⚡ Querying vector database (ChromaDB) for document chunks...")
            company = intent_details.companies[0] if intent_details.companies else None
            qa_res = run_pdf_agent(rewritten_query, company=company)
            execution_logs.append("✓ PDF RAG answers compiled with citations")
            
            result_data = {
                "type": "pdf_qa",
                "qa_result": qa_res
            }
            
        elif intent == "MULTI_COMPANY_COMPARISON":
            companies = intent_details.companies
            if len(companies) < 2:
                # If coordinator didn't find enough explicit names, try to extract from query words
                companies = [w.strip().upper() for w in rewritten_query.replace(",", " ").split() if w.isupper() and len(w) <= 5]
                companies = list(set(companies))
                if len(companies) < 2:
                    raise ValueError("Comparison requires at least two company names or tickers (e.g. 'Compare Tesla and Apple').")
            
            execution_logs.append(f"⚡ Launching parallel research runnables for {', '.join(companies)}...")
            comparison_res = run_parallel_company_research(companies, investor_profile)
            execution_logs.append("✓ Parallel research completed")
            execution_logs.append("✓ Merged metrics and comparison table structured")
            
            for c in companies:
                ltm.add_frequently_researched_company(c)
                
            result_data = {
                "type": "comparison",
                "comparison": comparison_res,
                "companies": companies
            }
            
        elif intent == "FINANCIAL_CALCULATION":
            calc_q = intent_details.calculation_query if intent_details.calculation_query else rewritten_query
            execution_logs.append("⚡ Routing calculation to Python Financial Tool...")
            calc_res = run_calculation(calc_q)
            execution_logs.append(f"✓ Calculation completed: {calc_res.formatted_result}")
            
            result_data = {
                "type": "calculation",
                "calculation": calc_res
            }
            
        elif intent == "REPORT_GENERATION":
            company = intent_details.companies[0] if intent_details.companies else rewritten_query
            execution_logs.append(f"⚡ Initializing sequential report workflow for '{company}'...")
            seq_results = run_sequential_report_workflow(company, investor_profile=investor_profile)
            execution_logs.append("✓ Research and document retrieval merged")
            execution_logs.append("✓ Investment report generated and saved locally")
            
            ltm.add_frequently_researched_company(company)
            result_data = {
                "type": "report",
                "report": seq_results["report"],
                "file_path": seq_results["file_path"],
                "company": company
            }
            
        elif intent == "EMAIL_REPORT":
            company = intent_details.companies[0] if intent_details.companies else "Unknown Company"
            email_addr = intent_details.email_address
            
            execution_logs.append(f"⚡ Starting sequential report + email workflow for '{company}'...")
            seq_results = run_sequential_report_workflow(company, recipient_email=email_addr, investor_profile=investor_profile)
            execution_logs.append("✓ Report generated and saved locally")
            execution_logs.append(f"✓ Email drafted and prepared for recipient '{email_addr}'")
            
            result_data = {
                "type": "email_draft",
                "email_request": seq_results["email_request"],
                "file_path": seq_results["file_path"],
                "report": seq_results["report"],
                "company": company
            }
            
        elif intent == "MEMORY":
            pref_text = intent_details.preference_text if intent_details.preference_text else rewritten_query
            execution_logs.append("⚡ SQLite Memory Agent processing investor preferences...")
            
            # Simple keyword matching to parse profile updates
            pref_lower = pref_text.lower()
            current_profile = ltm.get_investor_profile()
            
            updates = []
            if "low-risk" in pref_lower or "low risk" in pref_lower:
                current_profile.risk_profile = "Low"
                updates.append("Risk Profile -> Low")
            elif "high-risk" in pref_lower or "high risk" in pref_lower:
                current_profile.risk_profile = "High"
                updates.append("Risk Profile -> High")
            elif "medium-risk" in pref_lower or "medium risk" in pref_lower:
                current_profile.risk_profile = "Medium"
                updates.append("Risk Profile -> Medium")
                
            for industry in ["technology", "healthcare", "energy", "finance", "real estate", "semiconductor", "automotive"]:
                if industry in pref_lower:
                    ind_cap = industry.capitalize()
                    if ind_cap not in current_profile.preferred_industries:
                        current_profile.preferred_industries.append(ind_cap)
                        updates.append(f"Preferred Industry -> {ind_cap}")
                        
            if "horizon" in pref_lower or "years" in pref_lower:
                # Try to extract horizon phrase
                for phrase in ["short term", "long term", "1-3 years", "5-10 years", "10+ years"]:
                    if phrase in pref_lower:
                        current_profile.investment_horizon = phrase.capitalize()
                        updates.append(f"Horizon -> {phrase.capitalize()}")
                        
            # Append custom preference details
            current_profile.custom_preferences = (
                f"{current_profile.custom_preferences}\n"
                f"- Saved preference: {pref_text}"
            ).strip()
            
            ltm.save_investor_profile(current_profile)
            execution_logs.append(f"✓ Investor preferences updated: {', '.join(updates) if updates else 'Saved custom notes'}")
            
            result_data = {
                "type": "memory_updated",
                "profile": current_profile,
                "updates": updates
            }
            
        else: # GENERAL_FINANCIAL_QUERY
            execution_logs.append("⚡ General financial query: routing to coordinator Chat Model...")
            model = get_llm()
            prompt = ChatPromptTemplate.from_messages([
                ("system", "You are the AlphaVest Capital Investment Coordinator. Help the user answer their general financial question. Use a professional tone, avoid absolute financial advice, and reference standard guidelines."),
                ("user", "{query}")
            ])
            chain = prompt | model
            response = chain.invoke({"query": rewritten_query})
            execution_logs.append("✓ Query completed")
            
            result_data = {
                "type": "general",
                "answer": response.content
            }
            
    except Exception as e:
        execution_logs.append(f"❌ Error occurred: {str(e)}")
        result_data = {
            "type": "error",
            "message": f"AlphaVest AI encountered an error while executing the flow. Details: {str(e)}"
        }
        
    return result_data, execution_logs
