"""
OpenAI LLM integration for helpdesk responses.
"""
import asyncio
from typing import Optional, List, Dict, Any
from openai import AsyncOpenAI
from loguru import logger
from src.config import OpenAIConfig

class OpenAILLM:
    """OpenAI Language Model service for helpdesk responses."""
    
    def __init__(self, config: OpenAIConfig, system_prompt: str):
        """Initialize the LLM service."""
        self.config = config
        self.system_prompt = system_prompt
        self.client = AsyncOpenAI(api_key=config.api_key)
        self.conversation_history: List[Dict[str, str]] = []
        logger.info("OpenAI LLM service initialized")
    
    async def generate_response(self, user_input: str, maintain_context: bool = True) -> Optional[str]:
        """
        Generate a response to user input.
        
        Args:
            user_input: User's message/question
            maintain_context: Whether to maintain conversation context
            
        Returns:
            AI-generated response or None if generation fails
        """
        try:
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add conversation history if maintaining context
            if maintain_context:
                messages.extend(self.conversation_history)
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            # Generate response
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                stream=False
            )
            
            assistant_response = response.choices[0].message.content
            
            if assistant_response:
                # Update conversation history
                if maintain_context:
                    self.conversation_history.append({"role": "user", "content": user_input})
                    self.conversation_history.append({"role": "assistant", "content": assistant_response})
                    
                    # Limit conversation history to prevent token overflow
                    if len(self.conversation_history) > 20:
                        self.conversation_history = self.conversation_history[-20:]
                
                logger.info(f"Generated response for: {user_input[:50]}...")
                return assistant_response
            else:
                logger.warning("OpenAI response was empty")
                return None
                
        except Exception as e:
            logger.error(f"Error generating OpenAI response: {e}")
            return None
    
    async def generate_streaming_response(self, user_input: str, maintain_context: bool = True):
        """
        Generate a streaming response to user input.
        
        Args:
            user_input: User's message/question
            maintain_context: Whether to maintain conversation context
            
        Yields:
            Response chunks as they are generated
        """
        try:
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # Add conversation history if maintaining context
            if maintain_context:
                messages.extend(self.conversation_history)
            
            # Add current user input
            messages.append({"role": "user", "content": user_input})
            
            # Generate streaming response
            stream = await self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                stream=True
            )
            
            full_response = ""
            async for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    yield content
            
            # Update conversation history
            if maintain_context and full_response:
                self.conversation_history.append({"role": "user", "content": user_input})
                self.conversation_history.append({"role": "assistant", "content": full_response})
                
                # Limit conversation history to prevent token overflow
                if len(self.conversation_history) > 20:
                    self.conversation_history = self.conversation_history[-20:]
                    
        except Exception as e:
            logger.error(f"Error generating streaming OpenAI response: {e}")
    
    def clear_conversation_history(self):
        """Clear the conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """Get the current conversation history."""
        return self.conversation_history.copy()
    
    def set_system_prompt(self, new_prompt: str):
        """Update the system prompt."""
        self.system_prompt = new_prompt
        logger.info("System prompt updated")
    
    async def validate_connection(self) -> bool:
        """
        Validate the connection to OpenAI API.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            # Try a simple completion to validate API key
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            
            if response.choices and response.choices[0].message.content:
                logger.info("OpenAI connection validated successfully")
                return True
            else:
                logger.error("OpenAI connection validation failed: Empty response")
                return False
                
        except Exception as e:
            logger.error(f"OpenAI connection validation failed: {e}")
            return False
    
    async def analyze_intent(self, user_input: str) -> Dict[str, Any]:
        """
        Analyze user intent for better helpdesk routing.
        
        Args:
            user_input: User's message/question
            
        Returns:
            Dictionary containing intent analysis
        """
        try:
            intent_prompt = """
            Analyze the following customer message and categorize it:
            
            Categories:
            - technical_support: Technical issues, troubleshooting
            - billing: Billing, payment, subscription issues
            - general_inquiry: General questions, information requests
            - complaint: Complaints, negative feedback
            - compliment: Positive feedback, appreciation
            - urgent: Urgent issues requiring immediate attention
            
            Urgency levels: low, medium, high, critical
            
            Customer message: "{}"
            
            Respond with JSON format:
            {{
                "category": "category_name",
                "urgency": "urgency_level",
                "confidence": 0.8,
                "keywords": ["keyword1", "keyword2"]
            }}
            """.format(user_input)
            
            response = await self.client.chat.completions.create(
                model=self.config.model,
                messages=[{"role": "user", "content": intent_prompt}],
                max_tokens=100,
                temperature=0.3
            )
            
            # Parse the JSON response
            import json
            result = json.loads(response.choices[0].message.content)
            logger.info(f"Intent analysis completed for: {user_input[:30]}...")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing intent: {e}")
            return {
                "category": "general_inquiry",
                "urgency": "medium",
                "confidence": 0.5,
                "keywords": []
            }
