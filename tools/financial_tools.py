from typing import Dict, Any, Union, Optional
from models.schemas import CalculationResult

def calculate_percentage_change(old: float, new: float) -> CalculationResult:
    """Calculates the percentage change from an old value to a new value."""
    if old == 0:
        raise ValueError("The initial value (old) cannot be zero when calculating percentage change.")
    
    val = ((new - old) / old) * 100
    return CalculationResult(
        operation="Percentage Change",
        inputs={"old": old, "new": new},
        result=round(val, 4),
        formatted_result=f"{round(val, 2)}%",
        formula="((new - old) / old) * 100",
        explanation=f"Percentage change from {old} to {new} is calculated as (({new} - {old}) / {old}) * 100 = {round(val, 2)}%"
    )

def calculate_cagr(beginning: float, end: float, years: float) -> CalculationResult:
    """Calculates Compound Annual Growth Rate (CAGR)."""
    if beginning <= 0:
        raise ValueError("Beginning value must be greater than zero for CAGR calculation.")
    if end <= 0:
        raise ValueError("End value must be greater than zero for CAGR calculation.")
    if years <= 0:
        raise ValueError("Number of years must be greater than zero for CAGR calculation.")
    
    val = (end / beginning) ** (1 / years) - 1
    pct_val = val * 100
    return CalculationResult(
        operation="CAGR",
        inputs={"beginning": beginning, "end": end, "years": years},
        result=round(val, 4),
        formatted_result=f"{round(pct_val, 2)}%",
        formula="(end / beginning) ** (1 / years) - 1",
        explanation=f"CAGR from {beginning} to {end} over {years} years is calculated as ({end} / {beginning}) ** (1 / {years}) - 1 = {round(pct_val, 2)}%"
    )

def calculate_roi(initial: float, final: float) -> CalculationResult:
    """Calculates Return on Investment (ROI)."""
    if initial == 0:
        raise ValueError("Initial investment value cannot be zero for ROI calculation.")
    
    val = ((final - initial) / initial) * 100
    return CalculationResult(
        operation="ROI",
        inputs={"initial": initial, "final": final},
        result=round(val, 4),
        formatted_result=f"{round(val, 2)}%",
        formula="((final - initial) / initial) * 100",
        explanation=f"ROI on initial investment of {initial} returning {final} is calculated as (({final} - {initial}) / {initial}) * 100 = {round(val, 2)}%"
    )

def calculate_profit_margin(profit: float, revenue: float) -> CalculationResult:
    """Calculates Profit Margin."""
    if revenue <= 0:
        raise ValueError("Revenue must be greater than zero for profit margin calculation.")
    
    val = (profit / revenue) * 100
    return CalculationResult(
        operation="Profit Margin",
        inputs={"profit": profit, "revenue": revenue},
        result=round(val, 4),
        formatted_result=f"{round(val, 2)}%",
        formula="(profit / revenue) * 100",
        explanation=f"Profit margin for profit of {profit} on revenue of {revenue} is calculated as ({profit} / {revenue}) * 100 = {round(val, 2)}%"
    )

def calculate_revenue_growth(previous_revenue: float, current_revenue: float) -> CalculationResult:
    """Calculates Revenue Growth."""
    if previous_revenue <= 0:
        raise ValueError("Previous revenue must be greater than zero for growth calculation.")
    
    val = ((current_revenue - previous_revenue) / previous_revenue) * 100
    return CalculationResult(
        operation="Revenue Growth",
        inputs={"previous_revenue": previous_revenue, "current_revenue": current_revenue},
        result=round(val, 4),
        formatted_result=f"{round(val, 2)}%",
        formula="((current_revenue - previous_revenue) / previous_revenue) * 100",
        explanation=f"Revenue growth from {previous_revenue} to {current_revenue} is calculated as (({current_revenue} - {previous_revenue}) / {previous_revenue}) * 100 = {round(val, 2)}%"
    )

def run_calculation(query_desc: str, llm_or_client=None) -> CalculationResult:
    """
    Parses a financial math description (e.g. 'CAGR from 100 to 180 over 3 years')
    using an LLM to extract parameters, then runs the deterministic formula.
    """
    # If no LLM is provided, we will initialize one from config
    from config.settings import get_llm
    from langchain_core.prompts import ChatPromptTemplate
    from pydantic import BaseModel, Field
    
    # We define a helper schema for parameter extraction
    class CalculationParameters(BaseModel):
        operation: str = Field(description="One of: 'cagr', 'roi', 'percentage_change', 'profit_margin', 'revenue_growth'")
        beginning: Optional[float] = Field(default=None, description="Beginning or initial value or old value or previous revenue")
        end: Optional[float] = Field(default=None, description="Ending or final value or new value or current revenue")
        years: Optional[float] = Field(default=None, description="Number of years (required only for cagr)")
        profit: Optional[float] = Field(default=None, description="Profit value (required for profit margin)")
        revenue: Optional[float] = Field(default=None, description="Revenue value (required for profit margin)")
        initial: Optional[float] = Field(default=None, description="Initial investment (for ROI)")
        final: Optional[float] = Field(default=None, description="Final investment value (for ROI)")

    try:
        model = get_llm()
        structured_model = model.with_structured_output(CalculationParameters)
        
        prompt = ChatPromptTemplate.from_template(
            "Extract the math calculation details from the following user query: '{query}'"
        )
        chain = prompt | structured_model
        params = chain.invoke({"query": query_desc})
        
        op = params.operation.lower()
        if op == "cagr":
            # Map parameters intelligently if LLM puts them in different spots
            beg = params.beginning if params.beginning is not None else params.initial
            end_val = params.end if params.end is not None else params.final
            yrs = params.years
            if beg is None or end_val is None or yrs is None:
                raise ValueError("CAGR calculation requires beginning, end, and years parameters.")
            return calculate_cagr(beg, end_val, yrs)
            
        elif op == "roi":
            init = params.initial if params.initial is not None else params.beginning
            fin = params.final if params.final is not None else params.end
            if init is None or fin is None:
                raise ValueError("ROI calculation requires initial and final values.")
            return calculate_roi(init, fin)
            
        elif op == "percentage_change":
            old_val = params.beginning if params.beginning is not None else params.initial
            new_val = params.end if params.end is not None else params.final
            if old_val is None or new_val is None:
                raise ValueError("Percentage change calculation requires beginning (old) and end (new) values.")
            return calculate_percentage_change(old_val, new_val)
            
        elif op == "profit_margin":
            prof = params.profit if params.profit is not None else params.beginning
            rev = params.revenue if params.revenue is not None else params.end
            if prof is None or rev is None:
                raise ValueError("Profit margin calculation requires profit and revenue values.")
            return calculate_profit_margin(prof, rev)
            
        elif op == "revenue_growth":
            prev = params.beginning if params.beginning is not None else params.initial
            curr = params.end if params.end is not None else params.final
            if prev is None or curr is None:
                raise ValueError("Revenue growth calculation requires previous and current revenue values.")
            return calculate_revenue_growth(prev, curr)
            
        else:
            raise ValueError(f"Unsupported financial operation: {params.operation}")
            
    except Exception as e:
        # If extraction or execution fails, raise a custom exception with user-facing message
        raise ValueError(f"Failed to calculate. Details: {str(e)}")
