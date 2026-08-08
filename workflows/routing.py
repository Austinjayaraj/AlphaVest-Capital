from config.settings import get_llm
from config.prompts import COORDINATOR_SYSTEM_PROMPT
from models.schemas import CoordinatorIntent
from langchain_core.prompts import ChatPromptTemplate
import logging

def route_intent(query: str) -> CoordinatorIntent:
    """
    Analyzes the user query and returns a structured CoordinatorIntent object.
    It identifies which specialized workflows (such as NEWS, RESEARCH, calculations) to execute.
    """
    try:
        model = get_llm()
        structured_model = model.with_structured_output(CoordinatorIntent)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", COORDINATOR_SYSTEM_PROMPT),
            ("user", "User Query: '{query}'\n\nClassify intent and extract entities.")
        ])
        
        chain = prompt | structured_model
        intent_result = chain.invoke({"query": query})
        
        # Clean company names to uppercase, stripping whitespace
        if intent_result.companies:
            intent_result.companies = [c.strip().upper() for c in intent_result.companies if c.strip()]
            
        return intent_result
        
    except Exception as e:
        logging.error(f"Routing failed: {str(e)}")
        # Simple fallback parsing based on keyword heuristics
        query_lower = query.lower()
        
        # Heuristics fallback
        intent = "GENERAL_FINANCIAL_QUERY"
        companies = []
        
        if "news" in query_lower:
            intent = "NEWS"
        elif "cagr" in query_lower or "roi" in query_lower or "calculate" in query_lower:
            intent = "FINANCIAL_CALCULATION"
        elif "compare" in query_lower:
            intent = "MULTI_COMPANY_COMPARISON"
        elif "email" in query_lower or "send" in query_lower:
            intent = "EMAIL_REPORT"
        elif "generate" in query_lower and "report" in query_lower:
            intent = "REPORT_GENERATION"
        elif "remember" in query_lower or "preference" in query_lower:
            intent = "MEMORY"
        elif "risk" in query_lower or "annual report" in query_lower or "10-k" in query_lower:
            intent = "PDF_ANALYSIS"
        elif "research" in query_lower:
            intent = "COMPANY_RESEARCH"
            
        # Basic company extractor heuristic
        for word in query.split():
            if word.istitle() and len(word) > 2 and word.lower() not in ["research", "compare", "tesla", "google", "apple", "nvidia", "microsoft", "amazon", "meta"]:
                if word.upper() not in ["THE", "AND", "FOR"]:
                    companies.append(word.upper())
            # Explicit common checks
            for item in ["TESLA", "GOOGLE", "APPLE", "NVIDIA", "MICROSOFT", "AMAZON", "META", "TSLA", "NVDA", "MSFT", "GOOG"]:
                if item.lower() in query_lower and item not in companies:
                    companies.append(item)
                    
        return CoordinatorIntent(
            intent=intent,
            companies=companies,
            calculation_query=query if intent == "FINANCIAL_CALCULATION" else None
        )
