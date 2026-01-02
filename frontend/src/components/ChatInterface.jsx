import React, { useState, useRef, useEffect } from 'react';
import MessageList from './MessageList';
import ChatInput from './ChatInput';
import './ChatInterface.css';

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      content: 'Hello! I\'m your RAG assistant. I can help you find information from your uploaded documents. What would you like to know?',
      timestamp: new Date(),
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const [streamingMessage, setStreamingMessage] = useState('');
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom when new messages arrive
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingMessage]);

  const handleSendMessage = async (query) => {
    if (!query.trim() || isLoading) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: query,
      timestamp: new Date(),
    };

    setMessages(prev => [...prev, userMessage]);
    setIsLoading(true);
    setStreamingMessage('');

    try {
      // Import the streaming function
      const { chatWithStreaming } = await import('../services/api');

      let fullResponse = '';

      await chatWithStreaming(
        query,
        // onChunk
        (chunk) => {
          fullResponse += chunk;
          setStreamingMessage(fullResponse);
        },
        // onComplete
        () => {
          const assistantMessage = {
            id: Date.now() + 1,
            role: 'assistant',
            content: fullResponse,
            timestamp: new Date(),
          };
          setMessages(prev => [...prev, assistantMessage]);
          setStreamingMessage('');
          setIsLoading(false);
        },
        // onError
        (error) => {
          console.error('Streaming error:', error);
          const errorMessage = {
            id: Date.now() + 1,
            role: 'assistant',
            content: `Sorry, I encountered an error: ${error.message}. Please try again.`,
            timestamp: new Date(),
            isError: true,
          };
          setMessages(prev => [...prev, errorMessage]);
          setStreamingMessage('');
          setIsLoading(false);
        }
      );
    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: `Sorry, I couldn't process your request: ${error.message}. Please try again.`,
        timestamp: new Date(),
        isError: true,
      };
      setMessages(prev => [...prev, errorMessage]);
      setIsLoading(false);
    }
  };

  const handleClearChat = () => {
    setMessages([
      {
        id: 1,
        role: 'assistant',
        content: 'Hello! I\'m your RAG assistant. I can help you find information from your uploaded documents. What would you like to know?',
        timestamp: new Date(),
      }
    ]);
    setStreamingMessage('');
  };

  return (
    <div className="chat-interface">
      <div className="chat-header">
        <h2>Chat with Documents</h2>
        <button
          className="clear-button"
          onClick={handleClearChat}
          disabled={isLoading}
        >
          Clear Chat
        </button>
      </div>

      <MessageList
        messages={messages}
        streamingMessage={streamingMessage}
        isLoading={isLoading}
      />

      <div ref={messagesEndRef} />

      <ChatInput
        onSendMessage={handleSendMessage}
        disabled={isLoading}
        placeholder={isLoading ? "Generating response..." : "Ask about your documents..."}
      />
    </div>
  );
};

export default ChatInterface;
