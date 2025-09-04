#!/usr/bin/env python3
import os
import asyncio
import time
from typing import Dict, List, Optional, AsyncGenerator, Any
from cerebras.cloud.sdk import Cerebras
from crewai import LLM
import structlog

logger = structlog.get_logger()

class CerebrasClient:
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("CEREBRAS_API_KEY")
        if not self.api_key:
            raise ValueError("CEREBRAS_API_KEY is required")
        
        self.client = Cerebras(api_key=self.api_key)
        self.model = "llama-4-maverick-17b-128e-instruct"
        self.max_retries = 3
        self.retry_delay = 1.0
    
    def get_llm(self) -> LLM:
        """Get CrewAI-compatible LLM instance using Cerebras"""
        return LLM(
            model=f"cerebras/{self.model}",
            api_key=self.api_key,
            base_url="https://api.cerebras.ai/v1",
            temperature=0.6,
            max_tokens=32768,
            top_p=0.9
        )
    
    async def chat_completion_async(self, messages: List[Dict[str, str]], stream: bool = False) -> Any:
        """Async chat completion with retry logic"""
        for attempt in range(self.max_retries):
            try:
                start_time = time.time()
                
                if stream:
                    return self.client.chat.completions.create(
                        messages=messages,
                        model=self.model,
                        stream=True,
                        max_completion_tokens=32768,
                        temperature=0.6,
                        top_p=0.9
                    )
                else:
                    response = self.client.chat.completions.create(
                        messages=messages,
                        model=self.model,
                        stream=False,
                        max_completion_tokens=32768,
                        temperature=0.6,
                        top_p=0.9
                    )
                    
                    duration = time.time() - start_time
                    logger.info("Chat completion completed", 
                              duration=duration, 
                              attempt=attempt + 1)
                    return response
                    
            except Exception as e:
                logger.warning("Chat completion attempt failed", 
                             attempt=attempt + 1, 
                             error=str(e))
                
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.retry_delay * (2 ** attempt))
                else:
                    logger.error("All chat completion attempts failed", error=str(e))
                    raise
    
    def chat_completion(self, messages, stream=False):
        """Direct chat completion using Cerebras SDK (sync version)"""
        return self.client.chat.completions.create(
            messages=messages,
            model=self.model,
            stream=stream,
            max_completion_tokens=32768,
            temperature=0.6,
            top_p=0.9
        )
    
    async def stream_completion_async(self, messages: List[Dict[str, str]]) -> AsyncGenerator[str, None]:
        """Async stream chat completion for real-time responses"""
        try:
            stream = await self.chat_completion_async(messages, stream=True)
            
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            logger.error("Stream completion failed", error=str(e))
            yield f"Error: {str(e)}"
    
    def stream_completion(self, messages):
        """Stream chat completion for real-time responses (sync version)"""
        stream = self.client.chat.completions.create(
            messages=messages,
            model=self.model,
            stream=True,
            max_completion_tokens=32768,
            temperature=0.6,
            top_p=0.9
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    async def generate_ui_code(self, prompt: str, preview_type: str) -> Dict[str, Any]:
        """Generate UI code for a specific preview type"""
        system_prompt = f"""
        You are an expert UI/UX developer specializing in {preview_type} designs.
        Generate production-ready React/TypeScript code with Tailwind CSS.
        
        Requirements:
        - Use modern React patterns (hooks, functional components)
        - Implement responsive design (mobile-first)
        - Include proper TypeScript types
        - Use Tailwind CSS for styling
        - Ensure accessibility (ARIA labels, semantic HTML)
        - Add smooth animations and transitions
        - Make it visually appealing and professional
        
        Return the code as a complete React component.
        """
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = await self.chat_completion_async(messages)
            generated_code = response.choices[0].message.content
            
            return {
                "code": generated_code,
                "preview_type": preview_type,
                "generation_time": time.time(),
                "model": self.model
            }
        except Exception as e:
            logger.error("UI code generation failed", error=str(e))
            raise
    
    async def generate_preview_html(self, code: str, preview_type: str) -> str:
        """Generate standalone HTML preview from React code"""
        html_template = f"""
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>{preview_type.title()} Preview</title>
            <script src="https://unpkg.com/react@18/umd/react.development.js"></script>
            <script src="https://unpkg.com/react-dom@18/umd/react-dom.development.js"></script>
            <script src="https://unpkg.com/@babel/standalone/babel.min.js"></script>
            <script src="https://cdn.tailwindcss.com"></script>
            <style>
                body {{ margin: 0; padding: 0; font-family: system-ui, -apple-system, sans-serif; }}
            </style>
        </head>
        <body>
            <div id="root"></div>
            <script type="text/babel">
                {code}
                
                const root = ReactDOM.createRoot(document.getElementById('root'));
                root.render(React.createElement({preview_type.replace('-', '').title()}Component));
            </script>
        </body>
        </html>
        """
        
        return html_template
