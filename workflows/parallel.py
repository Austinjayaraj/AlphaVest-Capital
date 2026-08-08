from langchain_core.runnables import RunnableParallel, RunnableLambda
from agents.research_agent import run_research_agent
from agents.comparison_agent import run_comparison_agent
from models.schemas import CompanyResearch, CompanyComparison, InvestorProfile
from typing import List

def run_parallel_company_research(
    companies: List[str],
    investor_profile: InvestorProfile = None
) -> CompanyComparison:
    """
    Executes individual company research profiles concurrently using RunnableParallel,
    then merges them and generates a structured side-by-side comparison.
    """
    if not companies:
        raise ValueError("No companies specified for comparison.")
        
    if not investor_profile:
        investor_profile = InvestorProfile()
        
    # 1. Construct individual company research runnables
    runnables_map = {}
    for company in companies:
        # We bind the company name using default argument to avoid scoping closure issues in lambda
        runnables_map[company] = RunnableLambda(
            lambda x, c=company: run_research_agent(c, investor_profile)
        )
        
    # 2. Package into RunnableParallel
    parallel_chain = RunnableParallel(**runnables_map)
    
    # 3. Execute in parallel (LangChain handles threading internally)
    research_results_dict = parallel_chain.invoke({})
    
    # 4. Extract lists of CompanyResearch
    company_profiles = list(research_results_dict.values())
    
    # 5. Generate side-by-side comparative analysis using Comparison Agent
    comparison = run_comparison_agent(company_profiles, investor_profile)
    return comparison
