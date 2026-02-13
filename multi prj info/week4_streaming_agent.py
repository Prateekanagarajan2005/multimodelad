"""week4_streaming_agent.py
LangChain Pandas DataFrame Agent with streaming intermediate steps.
Captures "thought process" for real-time UI feedback.
"""
import pandas as pd
from typing import Optional, Any, List, Dict, Callable, Tuple
from config import OPENAI_API_KEY

LANGCHAIN_AVAILABLE = False

# Fallback classes for when imports fail
class BaseCallbackHandler:
    """Dummy callback handler when LangChain unavailable."""
    pass


try:
    from langchain_openai import ChatOpenAI
    from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
    try:
        from langchain.callbacks.base import BaseCallbackHandler as RealBaseCallbackHandler
    except ImportError:
        from langchain_core.callbacks.base import BaseCallbackHandler as RealBaseCallbackHandler
    try:
        from langchain_classic.agents.agent_types import AgentType
    except ImportError:
        try:
            from langchain.agents.agent_types import AgentType
        except ImportError:
            AgentType = None
    BaseCallbackHandler = RealBaseCallbackHandler
    LANGCHAIN_AVAILABLE = True
except ImportError as e:
    print(f"Warning: LangChain imports failed: {e}. Using fallback mode.")
    AgentType = None


class StreamingCallbackHandler(BaseCallbackHandler):
    """Callback handler to capture intermediate steps for streaming."""
    
    def __init__(self, step_callback: Optional[Callable] = None):
        """Initialize with a callback function to receive intermediate steps."""
        self.step_callback = step_callback
        self.steps: List[Dict[str, Any]] = []
        self.current_step = 0
    
    def on_agent_action(self, action, **kwargs):
        """Called when agent takes an action."""
        self.current_step += 1
        step_info = {
            "step": self.current_step,
            "type": "action",
            "tool": action.tool,
            "tool_input": action.tool_input,
            "message": f"Step {self.current_step}: Using tool '{action.tool}' with input: {action.tool_input}"
        }
        self.steps.append(step_info)
        if self.step_callback:
            self.step_callback(step_info)
    
    def on_agent_finish(self, finish, **kwargs):
        """Called when agent completes."""
        step_info = {
            "step": self.current_step + 1,
            "type": "finish",
            "output": finish.return_values.get("output", str(finish.return_values)),
            "message": f"Final Answer: {finish.return_values.get('output', str(finish.return_values))}"
        }
        self.steps.append(step_info)
        if self.step_callback:
            self.step_callback(step_info)
    
    def on_tool_end(self, output, **kwargs):
        """Called when tool execution completes."""
        step_info = {
            "step": self.current_step,
            "type": "tool_result",
            "output": str(output)[:200],  # Limit output length
            "message": f"Tool Result: {str(output)[:200]}"
        }
        self.steps.append(step_info)
        if self.step_callback:
            self.step_callback(step_info)


class StreamingPandasAgent:
    """Pandas DataFrame Agent with streaming intermediate steps."""
    
    def __init__(self, csv_path: str, verbose: bool = False):
        """Initialize the agent with a CSV file."""
        self.csv_path = csv_path
        self.df = pd.read_csv(csv_path)
        self.verbose = verbose
        self.agent = None
        self.last_steps: List[Dict[str, Any]] = []
        
        if LANGCHAIN_AVAILABLE and OPENAI_API_KEY:
            try:
                llm = ChatOpenAI(model='gpt-3.5-turbo', temperature=0)
                # Try to use AgentType.OPENAI_FUNCTIONS if available,
                # otherwise use 'openai-tools' string
                try:
                    from langchain_classic.agents.agent_types import AgentType
                    agent_type = AgentType.OPENAI_FUNCTIONS
                except (ImportError, AttributeError):
                    agent_type = 'openai-tools'
                
                self.agent = create_pandas_dataframe_agent(
                    llm,
                    self.df,
                    agent_type=agent_type,
                    verbose=verbose,
                    allow_dangerous_code=True
                )
            except Exception as e:
                print(f"Warning: LangChain agent initialization failed: {e}")
                self.agent = None
        else:
            if not LANGCHAIN_AVAILABLE:
                print("Warning: LangChain not available. Fallback mode enabled.")
            if not OPENAI_API_KEY:
                print("Warning: OpenAI API key not set. Fallback mode enabled.")
    
    def query_with_streaming(self, question: str, step_callback: Optional[Callable] = None):
        """Execute a question with streaming intermediate steps."""
        self.last_steps = []
        
        if self.agent:
            try:
                callback_handler = StreamingCallbackHandler(step_callback)
                result = self.agent.invoke(
                    {"input": question},
                    config={"callbacks": [callback_handler]}
                )
                self.last_steps = callback_handler.steps
                return result.get('output', str(result)), callback_handler.steps
            except Exception as e:
                error_step = {
                    "step": 1,
                    "type": "error",
                    "error": str(e),
                    "message": f"Agent Error: {str(e)}"
                }
                self.last_steps = [error_step]
                if step_callback:
                    step_callback(error_step)
                fallback_result = self._fallback_query(question)
                return fallback_result, [error_step]
        else:
            fallback_result = self._fallback_query(question)
            fallback_steps = [{
                "step": 1,
                "type": "fallback",
                "message": "Using fallback mode (LangChain unavailable)"
            }]
            self.last_steps = fallback_steps
            if step_callback:
                step_callback(fallback_steps[0])
            return fallback_result, fallback_steps
    
    def _fallback_query(self, question: str) -> str:
        """Fallback: Simple heuristic-based responses for common queries."""
        question_lower = question.lower()
        
        if 'how many rows' in question_lower or 'total rows' in question_lower:
            return f"The dataset has {len(self.df)} rows."
        
        elif 'columns' in question_lower and ('what' in question_lower or 'list' in question_lower):
            return f"Columns: {', '.join(self.df.columns.tolist())}"
        
        elif 'mean' in question_lower or 'average' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        mean_val = self.df[col].mean()
                        return f"The mean value of '{col}' is {mean_val:.2f}."
                    except Exception as e:
                        return f"Cannot calculate mean for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        elif 'sum' in question_lower or ('total' in question_lower and 'sold' in question_lower):
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        sum_val = self.df[col].sum()
                        return f"The sum of '{col}' is {sum_val:.0f}."
                    except Exception as e:
                        return f"Cannot calculate sum for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        elif 'max' in question_lower or 'maximum' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        max_val = self.df[col].max()
                        return f"The maximum value of '{col}' is {max_val}."
                    except Exception as e:
                        return f"Cannot find maximum for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        elif 'min' in question_lower or 'minimum' in question_lower:
            for col in self.df.columns:
                if col.lower() in question_lower:
                    try:
                        min_val = self.df[col].min()
                        return f"The minimum value of '{col}' is {min_val}."
                    except Exception as e:
                        return f"Cannot find minimum for '{col}': {e}"
            return "Could not find a numeric column in the question."
        
        else:
            return "Query not recognized in fallback mode. Please use LangChain with OpenAI for complex queries."
    
    def get_dataframe_info(self) -> str:
        """Return basic info about the DataFrame."""
        info_str = f"Dataset: {self.csv_path}\n"
        info_str += f"Shape: {self.df.shape[0]} rows, {self.df.shape[1]} columns\n"
        info_str += f"Columns: {', '.join(self.df.columns.tolist())}\n"
        info_str += f"Data Types:\n{self.df.dtypes}\n"
        return info_str
