class OKTIMAS_PydanticAI:
    """Pydantic AI integration for OKTIMAS agent."""
    
    def __init__(self, config: Optional[Dict] = None):
        """Initialize Pydantic AI integration.
        
        Args:
            config: Optional configuration dictionary for Pydantic AI setup.
        """
        self.config = config or {}
        self.model_name = self.config.get("model_name", "pydantic-ai:default")
        self.system_prompt = self.config.get("system_prompt", "You are OKTIMAS AI assistant.")
        self.temperature = self.config.get("temperature", 0.7)
        self._initialized = False
        self._agent = None
    
    def initialize(self) -> bool:
        """Initialize the Pydantic AI framework and agent.
        
        Returns:
            bool: True if initialization successful, False otherwise.
        """
        try:
            # Try to import pydantic-ai
            try:
                import pydantic_ai
                logger.info("Pydantic AI framework imported successfully")
            except ImportError:
                logger.warning("pydantic-ai not installed. Installing...")
                import subprocess
                subprocess.check_call([sys.executable, "-m", "pip", "install", "pydantic-ai"])
                import pydantic_ai
                logger.info("pydantic-ai installed and imported successfully")
            
            # Try to import pydantic-ai-agent if available
            try:
                from pydantic_ai import Agent
                logger.info("pydantic_ai.Agent available")
            except ImportError:
                logger.warning("pydantic_ai.Agent not available")
                from pydantic_ai import Agent
                logger.info("pydantic_ai.Agent loaded via fallback")
            
            self._initialized = True
            logger.info(f"Pydantic AI initialized with model: {self.model_name}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Pydantic AI: {e}")
            self._initialized = False
            return False
    
    def generate_response(self, message: str, context: Optional[Dict] = None) -> Optional[str]:
        """Generate a response using Pydantic AI.
        
        Args:
            message: The user message to respond to.
            context: Optional context dictionary.
            
        Returns:
            Generated response string or None if failed.
        """
        if not self._initialized:
            if not self.initialize():
                return None
        
        try:
            prompt = message
            if context:
                prompt += f"\nContext: {context}"
            
            result = self.create_agent(prompt)
            if result:
                return str(result)
            return None
            
        except Exception as e:
            logger.error(f"Error generating Pydantic AI response: {e}")
            return None
    
    def command_handler(self, command: str, args: Optional[Dict] = None) -> Optional[str]:
        """Handle Pydantic AI-related commands.
        
        Supported commands:
        - "pydantic-ai create": Create a new Pydantic AI agent
        - "pydantic-ai generate": Generate a response
        - "pydantic-ai status": Check initialization status
        
        Args:
            command: The command to execute.
            args: Optional command arguments.
            
        Returns:
            Command result or None if unsupported/failed.
        """
        command = command.lower().strip()
        
        if command == "pydantic-ai status":
            if self._initialized:
                return f"Pydantic AI initialized: model={self.model_name}, temperature={self.temperature}"
            return "Pydantic AI not initialized"
        
        elif command == "pydantic-ai create" and args:
            prompt = args.get("prompt", "")
            if prompt:
                result = self.create_agent(prompt)
                return str(result) if result else "Failed to create agent"
            return "No prompt provided for agent creation"
        
        elif command == "pydantic-ai generate" and args:
            message = args.get("message", "")
            if message:
                result = self.generate_response(message, args.get("context"))
                return str(result) if result else "Failed to generate response"
            return "No message provided for generation"
        
        else:
            return f"Unknown Pydantic AI command: {command}. Available: pydantic-ai status, pydantic-ai create, pydantic-ai generate"
    
    def get_status(self) -> Dict[str, Any]:
        """Get current Pydantic AI integration status.
        
        Returns:
            Dictionary with status information.
        """
        return {
            "framework": "Pydantic AI",
            "initialized": self._initialized,
            "model_name": self.model_name,
            "temperature": self.temperature,
        }
    
    # Singleton instance for OKTIMAS system
_pydantic_ai_instance: Optional[OKTIMAS_PydanticAI] = None


def get_pydantic_ai() -> OKTIMAS_PydanticAI:
    """Get or create the singleton Pydantic AI instance.
    
    Returns:
        OKTIMAS_PydanticAI instance.
    """
    global _pydantic_ai_instance
    if _pydantic_ai_instance is None:
        _pydantic_ai_instance = OKTIMAS_PydanticAI()
    return _pydantic_ai_instance


def initialize_pydantic_ai(config: Optional[Dict] = None) -> bool:
    """Initialize the global Pydantic AI instance.
    
    Args:
        config: Optional configuration for Pydantic AI.
        
    Returns:
        True if initialization successful.
    """
    global _pydantic_ai_instance
    _pydantic_ai_instance = OKTIMAS_PydanticAI(config)
    return _pydantic_ai_instance.initialize()


def create_agent(prompt: str, model: Optional[str] = None) -> Optional[Any]:
    """Create a Pydantic AI agent.
    
    Args:
        prompt: The prompt for the agent.
        model: Optional model name.
        
    Returns:
        Agent response or None.
    """
    return get_pydantic_ai().create_agent(prompt, model)


def generate_response(message: str, context: Optional[Dict] = None) -> Optional[str]:
    """Generate a response using Pydantic AI.
    
    Args:
        message: User message.
        context: Optional context.
        
    Returns:
        Generated response or None.
    """
    return get_pydantic_ai().generate_response(message, context)


def command_handler(command: str, args: Optional[Dict] = None) -> Optional[str]:
    """Handle Pydantic AI commands.
    
    Args:
        command: The command to handle.
        args: Optional arguments.
        
    Returns:
        Command result or None.
    """
    return get_pydantic_ai().command_handler(command, args)


def get_status() -> Dict[str, Any]:
    """Get Pydantic AI status.
    
    Returns:
        Status dictionary.
    """
    return get_pydantic_ai().get_status()


def get_help_text() -> str:
    """Get Pydantic AI help text.
    
    Returns:
        Help text string.
    """
    return get_pydantic_ai().get_help_text()


# Allow running as standalone script
if __name__ == "__main__":
    print("OKTIMAS Pydantic AI Integration Tool")
    print("=" * 40)
    
    # Initialize
    instance = get_pydantic_ai()
    
    # Show status
    status = instance.get_status()
    print(f"Framework: {status['framework']}")
    print(f"Initialized: {status['initialized']}")
    print(f"Model: {status['model_name']}")
    
    # Show help
    print(f"\n{instance.get_help_text()}")
    
    # Test basic functionality
    if status['initialized']:
        result = instance.generate_response("Hello, how are you?")
        print(f"Test response: {result}")
    else:
        print("Pydantic AI not fully initialized - would auto-install dependencies")
