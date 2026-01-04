import React, { useState, useRef, useEffect } from 'react';
import { Send, User, Bot } from 'lucide-react';
import ToolCall from './ToolCall';

// Medication Pill Icon Component
const PillIcon: React.FC<{ className?: string }> = ({ className }) => (
  <svg 
    width={24}
    height={24}
    viewBox="0 0 24 24" 
    fill="none" 
    xmlns="http://www.w3.org/2000/svg"
    className={className}
  >
    {/* Red left half - rounded on left, square on right */}
    <path
      d="M 7 8 
         C 4.79 8 3 9.79 3 12 
         C 3 14.21 4.79 16 7 16
         L 12 16
         L 12 8
         L 7 8 Z"
      fill="#EF4444"
    />
    {/* Yellow right half - square on left, rounded on right */}
    <path
      d="M 12 8
         L 17 8
         C 19.21 8 21 9.79 21 12
         C 21 14.21 19.21 16 17 16
         L 12 16
         L 12 8 Z"
      fill="#FCD34D"
    />
    {/* White dividing line */}
    <line 
      x1={12}
      y1={8}
      x2={12}
      y2={16}
      stroke="white" 
      strokeWidth={1.5}
    />
  </svg>
);

interface Message {
  role: 'user' | 'assistant';
  content: string;
  toolCalls?: { name: string; args: string }[];
  contentSegments?: string[];
}

const Chat: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (!isLoading) {
      inputRef.current?.focus();
    }
  }, [isLoading]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    const chatMessages = [...messages, userMessage].map(m => ({
      role: m.role,
      content: m.content,
    }));

    try {
      const response = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: chatMessages }),
      });

      if (!response.body) throw new Error('No response body');

      const reader = response.body.getReader();
      const decoder = new TextDecoder();
      let assistantMessage: Message = { role: 'assistant', content: '', toolCalls: [], contentSegments: [''] };
      
      setMessages(prev => [...prev, assistantMessage]);

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        const chunk = decoder.decode(value);
        const lines = chunk.split('\n');

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const dataStr = line.slice(6);
            if (dataStr === '[DONE]') continue;

            try {
              const data = JSON.parse(dataStr);
              if (data.type === 'content') {
                assistantMessage.content += data.content;
                // Update the current segment - create new array to ensure React detects the change
                const segments = [...(assistantMessage.contentSegments || [''])];
                segments[segments.length - 1] = segments[segments.length - 1] + data.content;
                assistantMessage.contentSegments = segments;
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = { ...assistantMessage };
                  return newMessages;
                });
              } else if (data.type === 'tool_call') {
                assistantMessage.toolCalls = [...(assistantMessage.toolCalls || []), { name: data.name, args: data.args }];
                // Start a new content segment after tool call
                assistantMessage.contentSegments = [...(assistantMessage.contentSegments || ['']), ''];
                setMessages(prev => {
                  const newMessages = [...prev];
                  newMessages[newMessages.length - 1] = { ...assistantMessage };
                  return newMessages;
                });
              }
            } catch (e) {
              console.error('Error parsing SSE data:', e);
            }
          }
        }
      }
    } catch (error) {
      console.error('Chat error:', error);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full min-h-[500px] w-full p-4 bg-white/90 backdrop-blur border border-blue-100 shadow-2xl rounded-2xl overflow-hidden">
      <div className="flex-1 min-h-0 overflow-y-auto p-4 space-y-4 bg-gradient-to-b from-white to-blue-50/60 rounded-xl">
        {messages.map((m, i) => (
          <div key={i} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] p-3 rounded-lg ${m.role === 'user' ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-800'}`}>
              <div className="flex items-center gap-2 mb-1 text-xs opacity-70">
                {m.role === 'user' ? <User size={14} /> : <Bot size={14} />}
                <span>{m.role === 'user' ? 'You' : 'Pharmacist Assistant'}</span>
              </div>
              {m.role === 'assistant' && m.toolCalls && m.toolCalls.length > 0 ? (
                <>
                  {m.contentSegments?.map((segment, segIdx) => (
                    <React.Fragment key={segIdx}>
                      {segment && <div className="whitespace-pre-wrap" dir="auto">{segment}</div>}
                      {segIdx < (m.toolCalls?.length || 0) && m.toolCalls?.[segIdx] && (
                        <ToolCall name={m.toolCalls[segIdx].name} args={m.toolCalls[segIdx].args} />
                      )}
                    </React.Fragment>
                  ))}
                </>
              ) : (
                <div className="whitespace-pre-wrap" dir="auto">{m.content}</div>
              )}
            </div>
          </div>
        ))}
        {isLoading && !messages[messages.length - 1]?.content && (
          <div className="flex justify-start">
            <div className="bg-gray-100 p-3 rounded-lg">
              <PillIcon className="animate-spin text-blue-600" />
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      <div className="border-t border-blue-100 bg-white/90 backdrop-blur p-4 flex gap-2">
        <input
          type="text"
          value={input}
          dir="auto"
          ref={inputRef}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && handleSend()}
          placeholder="Ask about medications, stock, or prescriptions..."
          className="flex-1 border rounded-lg px-4 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500"
          disabled={isLoading}
        />
        <button
          onClick={handleSend}
          disabled={isLoading}
          className="bg-blue-600 text-white p-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          <Send size={20} />
        </button>
      </div>
    </div>
  );
};

export default Chat;
