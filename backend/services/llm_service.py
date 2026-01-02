"""
LLM Service - Handles OpenAI API interactions
"""

import os
import openai
from typing import List, Dict, Any, Optional, Iterator


class LLMService:
    """Service for Large Language Model operations using OpenAI"""

    def __init__(self):
        openai.api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")

    def generate_completion(
        self,
        prompt: str,
        max_tokens: int = 1000,
        temperature: float = 0.7,
        stream: bool = False
    ) -> str:
        """
        Generate a completion using OpenAI

        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            stream: Whether to stream the response

        Returns:
            Generated text
        """
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=temperature,
                stream=stream
            )

            if stream:
                return response  # Return the iterator for streaming
            else:
                return response.choices[0].message.content

        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")

    def generate_rag_response(
        self,
        query: str,
        context: str,
        max_tokens: int = 1000,
        temperature: float = 0.7
    ) -> str:
        """
        Generate a RAG response using context and query

        Args:
            query: User query
            context: Retrieved context documents
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Generated response
        """
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {query}

Instructions:
- Answer based only on the provided context
- If the context doesn't contain enough information to answer the question, say so
- Be concise but comprehensive
- Use the information from the context to support your answer

Answer:"""

        return self.generate_completion(
            prompt=prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            stream=False
        )

    def stream_rag_response(
        self,
        query: str,
        context: str,
        max_tokens: int = 1000,
        temperature: float = 0.7
    ) -> Iterator[str]:
        """
        Stream a RAG response token by token

        Args:
            query: User query
            context: Retrieved context documents
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Yields:
            Text chunks as they are generated
        """
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.

Context:
{context}

Question: {query}

Instructions:
- Answer based only on the provided context
- If the context doesn't contain enough information to answer the question, say so
- Be concise but comprehensive
- Use the information from the context to support your answer

Answer:"""

        try:
            response = self.generate_completion(
                prompt=prompt,
                max_tokens=max_tokens,
                temperature=temperature,
                stream=True
            )

            for chunk in response:
                if chunk.choices[0].delta.get("content"):
                    yield chunk.choices[0].delta.content

        except Exception as e:
            yield f"Error: {str(e)}"
