import os
import sys

# Track availability
OPENAI_AGENTS_SDK_AVAILABLE = False
import_error = None

# Try to import OpenAI Agents SDK with fallback
try:
    import openai
    # Check if agents SDK is available
    try:
        from openai import agents
        OPENAI_AGENTS_SDK_AVAILABLE = True
        print(f"✅ OpenAI Agents SDK is available")
    except ImportError:
        try:
            from openai import beta
            OPENAI_AGENTS_SDK_AVAILABLE = True
            print(f"✅ OpenAI Beta SDK (agents) is available")
        except ImportError:
            OPENAI_AGENTS_SDK_AVAILABLE = False
            print(f"⚠️ OpenAI Agents SDK not fully available")
            print("   Install with: pip install openai (may need additional packages)")
except ImportError as e:
    import_error = str(e)
    OPENAI_AGENTS_SDK_AVAILABLE = False
    print(f"⚠️ OpenAI not available: {e}")
    print("   Install with: pip install openai")

class OKTIMAS_AgentsSDK:
    """Wrapper for OpenAI Agents SDK with safety checks."""
    
    def __init__(self, api_key: str = None, model: str = "gpt-4o-mini", temperature: float = 0.7):
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model
        self.temperature = temperature
        
        # Configure API key
        if self.api_key:
            os.environ['OPENAI_API_KEY'] = self.api_key
        
        # Check OpenAI Agents SDK availability
        if not OPENAI_AGENTS_SDK_AVAILABLE:
            raise ImportError("OpenAI Agents SDK not available. Install with: pip install openai[agents]")
        
        print(f"✅ OKTIMAS Agents SDK initialized with model: {self.model}")
    
    def create_agent(self, name: str, instructions: str, model: str = None) -> object:
        """Create an OpenAI agent."""
        try:
            from openai import Agent
            
            agent = Agent(
                name=name,
                instructions=instructions,
                model=model or self.model,
                temperature=self.temperature
            )
            return agent
        except Exception as e:
            print(f"❌ OpenAI agent creation error: {str(e)}")
            return None
    
    def generate_response(self, agent: object, prompt: str) -> str:
        """Generate a response from an OpenAI agent."""
        try:
            if agent is None:
                return "❌ Agent not initialized"
            
            result = agent.generate(prompt)
            return result if result else "❌ No response from agent"
        except Exception as e:
            return f"❌ Error generating response: {str(e)}"
    
    def command_handler(self, text: str = "") -> str:
        """Command handler for OpenAI Agents SDK operations."""
        t = (text or "").strip()
        low = t.lower()
        
        if not t:
            return self._help_text()
        
        # openai-agents command
        if low.startswith("openai-agents "):
            parts = t[len("openai-agents "):].strip().split(" ", 1)
            command = parts[0] if len(parts) > 0 else ""
            argument = parts[1] if len(parts) > 1 else ""
            
            if command == "create" and argument:
                return self._create_agent_cmd(argument)
            
            elif command == "generate" and argument:
                return self._generate_cmd(argument)
            
            else:
                return self._help_text()
        
        return "❌ Unknown OpenAI-agents command. Use 'openai-agents create <name> <instructions>', 'openai-agents generate <prompt>', or 'openai-agents help'."
    
    def _create_agent_cmd(self, argument: str) -> str:
        """Handle create command."""
        try:
            # Parse: create <name> <instructions>
            parts = argument.split(" ", 2)
            if len(parts) < 2:
                return "❌ Please specify name and instructions. Usage: openai-agents create <name> <instructions>"
            
            name = parts[0]
            instructions = parts[1] if len(parts) > 1 else ""
            
            # Create agent
            agent = self.create_agent(name, instructions)
            
            if not agent:
                return "❌ Could not create OpenAI agent. Check API keys."
            
            return f"✅ OpenAI agent created: {name}\n   Model: {self.model}\n   Instructions: {instructions[:50]}..."
            
        except Exception as e:
            return f"❌ Error creating agent: {str(e)}"
    
    def _generate_cmd(self, argument: str) -> str:
        """Handle generate command."""
        try:
            # Simple generate without specific agent
            return self.generate_response(None, argument)
        except Exception as e:
            return f"❌ Error generating: {str(e)}"
    
    def _help_text(self) -> str:
        """Display help text."""
        return """🔓 OPENAI AGENTS SDK COMMAND — OKTIMAS v1.0

Usage:
  openai-agents create <name> <instructions>    - Create an OpenAI agent
  openai-agents generate <prompt>               - Generate a response
  openai-agents help                            - Show this help text

Examples:
  openai-agents create "Writer" "Write creative stories about AI"
  openai-agents generate "What is artificial intelligence?"
  openai-agents help

Features:
  - OpenAI's official agent framework
  - Agent creation with instructions
  - Response generation
  - Model routing and selection
  - Temperature control

Note: Requires OpenAI API key and OpenAI Agents SDK installation.
Full functionality available with 'pip install openai[agents]'.
"""
    


# Create instance for command handler
agents_sdk_instance = OKTIMAS_AgentsSDK()


def openai_agents_sdk_command(text: str = "") -> str:
    """Command handler for OpenAI Agents SDK integration."""
    return agents_sdk_instance.command_handler(text)


# For direct execution
if __name__ == "__main__":
    print(openai_agents_sdk_command())