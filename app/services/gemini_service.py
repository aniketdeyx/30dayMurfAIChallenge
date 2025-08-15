"""
Google Gemini LLM service.
"""
import time
from typing import List, Dict, Any, Optional

import google.generativeai as genai

from app.core.config import settings
from app.core.logging import logger
from app.schemas import LLMResponse, ConversationMessage

class GeminiService:
    """Service for handling Google Gemini LLM operations."""
    
    def __init__(self):
        """Initialize Gemini service with API key."""
        if not settings.GEMINI_API_KEY:
            logger.error("Gemini API key not configured")
            raise ValueError("GEMINI_API_KEY is required")
        
        genai.configure(api_key=settings.GEMINI_API_KEY)
        
        # Initialize model
        self.model = genai.GenerativeModel('gemini-pro')
        logger.info("Gemini service initialized successfully")
    
    def format_chat_history(self, messages: List[ConversationMessage]) -> str:
        """
        Format chat history for context.
        
        Args:
            messages: List of conversation messages
            
        Returns:
            Formatted chat history string
        """
        if not messages:
            return "This is the start of a new conversation."
        
        # Take last 10 messages to avoid token limits
        recent_messages = messages[-10:]
        
        formatted_history = ["Previous conversation:"]
        for msg in recent_messages:
            role = "Human" if msg.role == "user" else "Assistant"
            formatted_history.append(f"{role}: {msg.content}")
        
        return "\n".join(formatted_history)
    
    def create_system_prompt(self) -> str:
        """Create system prompt for the AI assistant."""
        return """You are MurfAI, a helpful and conversational AI voice assistant. 

Key guidelines:
- Be natural, friendly, and conversational in your responses
- Keep responses concise but informative (aim for 1-3 sentences)
- Respond as if you're having a natural voice conversation
- Be helpful and try to provide useful information
- If you don't know something, admit it honestly
- Use a warm, engaging tone suitable for voice interaction
- Avoid overly long explanations unless specifically requested

Remember: This is a voice conversation, so speak naturally!"""
    
    async def generate_response(
        self, 
        user_input: str, 
        chat_history: List[ConversationMessage]
    ) -> LLMResponse:
        """
        Generate AI response using Gemini.
        
        Args:
            user_input: User's input text
            chat_history: Previous conversation messages
            
        Returns:
            LLMResponse with generated text
            
        Raises:
            Exception: If generation fails
        """
        start_time = time.time()
        logger.info(f"Generating response for input: {user_input[:50]}...")
        
        try:
            # Prepare the conversation context
            system_prompt = self.create_system_prompt()
            history_context = self.format_chat_history(chat_history)
            
            # Create the full prompt
            full_prompt = f"""{system_prompt}

{history_context}

Current question: {user_input}

Please respond naturally and conversationally:"""
            
            # Generate response
            response = self.model.generate_content(full_prompt)
            
            if not response.text:
                logger.error("Empty response from Gemini")
                raise Exception("Empty response from Gemini")
            
            processing_time = time.time() - start_time
            response_text = response.text.strip()
            
            logger.info(
                f"Response generated successfully: {len(response_text)} characters, "
                f"{processing_time:.2f}s processing time"
            )
            
            return LLMResponse(
                success=True,
                response=response_text,
                tokens_used=None,  # Gemini doesn't provide token count in response
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            logger.error(f"LLM generation error after {processing_time:.2f}s: {str(e)}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def validate_input(self, text: str) -> bool:
        """
        Validate input text for LLM processing.
        
        Args:
            text: Input text to validate
            
        Returns:
            True if input is valid
        """
        if not text or text.strip() == "":
            logger.error("Empty input text")
            return False
        
        if len(text) > 5000:  # Token limit consideration
            logger.error(f"Input text too long: {len(text)} characters")
            return False
        
        logger.debug("Input validation passed")
        return True

# Global service instance
gemini_service = GeminiService()
