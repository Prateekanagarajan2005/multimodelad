"""week4_pandas_agent.py
LangChain-based Pandas DataFrame Agent for natural language queries.
Uses OpenAI to generate Pandas code and execute it safely.
"""
import pandas as pd
from typing import Optional, Any
from config import OPENAI_API_KEY

try:
    from langchain_openai import ChatOpenAI
    from langchain.agents.agent_types import AgentType
    from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False


class PandasAgent:
    def __init__(self, csv_path: str, verbose: bool = False):
        """Initialize the Pandas DataFrame Agent with a CSV file."""
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.verbose = verbose
        self.agent = None
        
        if LANGCHAIN_AVAILABLE and OPENAI_API_KEY:
            try:
                llm = ChatOpenAI(model='gpt-3.5-turbo', temperature=0)
                self.agent = create_pandas_dataframe_agent(
                    llm,
                    self.df,
                    agent_type=AgentType.OPENAI_FUNCTIONS,
                    verbose=verbose,
                    allow_dangerous_code=True
                )
            except Exception as e:
                print(f"Warning: LangChain agent initialization failed: {e}")
                self.agent = None
        else:
            print("Warning: LangChain or OpenAI API key not available. Fallback to manual Pandas.")
    
    def query(self, question: str) -> str:
        """Execute a natural language question against the DataFrame."""
        if self.agent:
            try:
                result = self.agent.invoke({"input": question})
                return result.get('output', str(result))
            except Exception as e:
                print(f"Agent query failed: {e}. Falling back to manual execution.")
                return self._fallback_query(question)
        else:
            return self._fallback_query(question)
    
    def _fallback_query(self, question: str) -> str:
        """Fallback: Simple heuristic-based responses for common queries."""
        question_lower = question.lower()
        
        if 'how many rows' in question_lower or 'total rows' in question_lower:
            return f"The dataset has {len(self.df)} rows."
        
        elif 'columns' in question_lower and ('what' in question_lower or 'list' in question_lower):
            return f"Columns: {', '.join(self.df.columns.tolist())}"
        
        elif 'mean' in question_lower or 'average' in question_lower:
            # Extract column name
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        mean_val = self.df[col].mean()
                        return f"The mean value of '{col}' is {mean_val:.2f}."
                    except Exception as e:
                        return f"Cannot calculate mean for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        elif 'sum' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        sum_val = self.df[col].sum()
                        return f"The sum of '{col}' is {sum_val:.2f}."
                    except Exception as e:
                        return f"Cannot calculate sum for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        elif 'max' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        max_val = self.df[col].max()
                        return f"The max value of '{col}' is {max_val}."
                    except Exception as e:
                        return f"Cannot find max for '{col}': {e}"
        
        elif 'min' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        min_val = self.df[col].min()
                        return f"The min value of '{col}' is {min_val}."
                    except Exception as e:
                        return f"Cannot find min for '{col}': {e}"
        
        else:
            return "Query not recognized in fallback mode. Please use LangChain with OpenAI for complex queries."
    
    def get_dataframe_info(self) -> str:
        """Return basic info about the DataFrame."""
        info_str = f"Dataset: {self.csv_path}\n"
        info_str += f"Shape: {self.df.shape[0]} rows, {self.df.shape[1]} columns\n"
        info_str += f"Columns: {', '.join(self.df.columns.tolist())}\n"
        info_str += f"Data Types:\n{self.df.dtypes}\n"
        return info_str
