import { useState, useEffect, useRef } from 'react'
import { v4 as uuidv4 } from 'uuid';
import { Toaster, toast } from 'sonner';
import ChatHeader from './components/ChatHeader'
import MessageBubble from './components/MessageBubble'
import ChatInput from './components/ChatInput'

import TypingIndicator from './components/TypingIndicator'
import type { Message, ChatHistoryItem } from './types/chat'
import { streamChat } from './services/gemini'
import { MessageSquare } from 'lucide-react'

function App() {
  const [isOpen, setIsOpen] = useState(false);
  const [isClosing, setIsClosing] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isTyping, setIsTyping] = useState(false);
  
  const scrollRef = useRef<HTMLDivElement>(null);

  // Load history from localStorage on mount
  useEffect(() => {
    const saved = localStorage.getItem('ai_chat_history');
    if (saved) {
      setMessages(JSON.parse(saved));
    }
  }, []);

  // Save to localStorage on change
  useEffect(() => {
    if (messages.length > 0) {
      localStorage.setItem('ai_chat_history', JSON.stringify(messages.slice(-20)));
    }
  }, [messages]);

  // Robust auto-scroll to bottom
  const scrollToBottom = () => {
    if (scrollRef.current) {
      scrollRef.current.scrollTo({
        top: scrollRef.current.scrollHeight,
        behavior: 'smooth'
      });
    }
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isTyping]);

  const handleClose = () => {
    setIsClosing(true);
    setTimeout(() => {
      setIsOpen(false);
      setIsClosing(false);
      setMessages([]); // Clear active session history
      if (typeof window !== 'undefined') {
        localStorage.removeItem('ai_chat_history');
      }
    }, 300); // 300ms matches CSS animation duration
  };

  const handleMinimize = () => {
    setIsClosing(true);
    setTimeout(() => {
      setIsOpen(false);
      setIsClosing(false);
    }, 300);
  };

  const handleSendMessage = async (text: string) => {
    const userMessage: Message = {
      id: uuidv4(),
      role: 'user',
      content: text,
      timestamp: Date.now()
    };

    setMessages(prev => [...prev, userMessage]);
    setIsTyping(true);

    const history: ChatHistoryItem[] = messages.slice(-10).map(m => ({
      role: m.role,
      parts: [{ text: m.content }]
    }));

    const assistantMessageId = uuidv4();
    let currentAssistantContent = "";

    try {
      await streamChat(
        text,
        history,
        (chunk) => {
          setIsTyping(false);
          currentAssistantContent += chunk;
          
          setMessages(prev => {
            const existingIdx = prev.findIndex(m => m.id === assistantMessageId);
            const assistantMsg: Message = {
              id: assistantMessageId,
              role: 'model',
              content: currentAssistantContent,
              timestamp: Date.now()
            };

            if (existingIdx !== -1) {
              const newMessages = [...prev];
              newMessages[existingIdx] = assistantMsg;
              return newMessages;
            } else {
              return [...prev, assistantMsg];
            }
          });
        },
        () => setIsTyping(false),
        (errText) => {
          setIsTyping(false);
          const errorMsg: Message = {
            id: uuidv4(),
            role: 'model',
            content: errText,
            timestamp: Date.now()
          };
          setMessages(prev => [...prev, errorMsg]);
          toast.error("Service is very busy. Please try again soon.");
        }
      );
    } catch (err: any) {
      setIsTyping(false);
      const errorMsg: Message = {
        id: uuidv4(),
        role: 'model',
        content: err.message || "I am experiencing high traffic right now. Please try again in a few seconds.",
        timestamp: Date.now()
      };
      setMessages(prev => [...prev, errorMsg]);
    }
  };

  if (!isOpen) {
    return (
      <>
        <Toaster position="top-center" richColors />
        <button
          onClick={() => setIsOpen(true)}
          style={{ backgroundColor: '#2563eb', color: 'white' }}
          className="fixed bottom-5 right-5 w-16 h-16 rounded-full flex items-center justify-center animate-fab-breathe hover:scale-110 active:scale-95 transition-all z-[99999]"
        >
          <MessageSquare size={30} />
        </button>
      </>
    );
  }

  return (
    <>
      <Toaster position="top-center" richColors />
      <div className={`fixed bottom-5 right-5 w-[400px] h-[600px] max-h-[80vh] bg-white/70 backdrop-blur-xl flex flex-col z-[99999] shadow-[0_8px_32px_0_rgba(31,38,135,0.15)] rounded-[20px] transition-all overflow-hidden border border-white/30 ${isClosing ? 'animate-pop-out' : 'animate-pop-in'}`}>
        
        {/* Fixed Header */}
        <div className="flex-none shadow-sm z-10">
          <ChatHeader 
            onClose={handleClose} 
            onMinimize={handleMinimize} 
          />
        </div>
        
        {/* Scrollable Message Area (flex: 1) */}
        <div 
          ref={scrollRef}
          className="flex-1 overflow-y-auto p-0 bg-transparent scroll-smooth flex flex-col"
        >
          <div className="flex-1" /> {/* Push messages to bottom */}
          
          <div className="max-w-2xl mx-auto w-full px-4 py-8">
            {messages.length === 0 && (
              <div className="flex flex-col items-center justify-center p-8 text-center space-y-6">
                <div 
                  className="w-20 h-20 bg-primary-light rounded-full flex items-center justify-center text-primary-blue text-4xl shadow-sm animate-slide-up" 
                  style={{ animationDelay: '0.1s' }}
                >
                  🏛️
                </div>
                <div className="space-y-2 animate-slide-up" style={{ animationDelay: '0.2s' }}>
                  <h4 className="font-playfair font-bold text-slate-800 text-2xl leading-tight">BookSaw</h4>
                  <p className="text-slate-500 text-sm max-w-xs mx-auto font-boutique">Established excellence in curation. How may I assist your literary journey today?</p>
                </div>
              </div>
            )}

            <div className="space-y-2">
              {messages.map((m) => (
                <MessageBubble key={m.id} message={m} />
              ))}
              {isTyping && <TypingIndicator />}
            </div>
          </div>
        </div>

        {/* Fixed Footer Stack */}
        <div className="flex-none bg-white/50 backdrop-blur-md border-t border-slate-100/50 p-4 pt-2">

          <div className="animate-slide-up" style={{ animationDelay: '0.4s' }}>
            <ChatInput onSend={handleSendMessage} disabled={isTyping} />
          </div>
        </div>
      </div>
    </>
  );
}

export default App;
