import { useState, useEffect, useRef } from 'react'
import { v4 as uuidv4 } from 'uuid';
import { Toaster, toast } from 'sonner';
import ChatHeader from './components/ChatHeader'
import MessageBubble from './components/MessageBubble'
import ChatInput from './components/ChatInput'
import SmartStarters from './components/SmartStarters'
import TypingIndicator from './components/TypingIndicator'
import type { Message, ChatHistoryItem } from './types/chat'
import { streamChat } from './services/gemini'
import { MessageSquare } from 'lucide-react'

function App() {
  const [isOpen, setIsOpen] = useState(false);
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
        (err) => {
          console.error("Chat Error:", err);
          setIsTyping(false);
          toast.error("Temporary connection issue", {
            description: "System is busy, please try again in a moment."
          });
        }
      );
    } catch (err: any) {
      setIsTyping(false);
      toast.error("Temporary connection issue", {
        description: err.message || "Please check your network."
      });
    }
  };

  if (!isOpen) {
    return (
      <>
        <Toaster position="top-center" richColors />
        <button
          onClick={() => setIsOpen(true)}
          className="fixed bottom-5 right-5 w-16 h-16 bg-primary-blue text-white rounded-full flex items-center justify-center shadow-xl hover:scale-110 active:scale-95 transition-all z-[9999]"
        >
          <MessageSquare size={30} />
        </button>
      </>
    );
  }

  return (
    <>
      <Toaster position="top-center" richColors />
      <div className="fixed bottom-5 right-5 w-[400px] h-[650px] max-h-[90vh] bg-white rounded-[15px] shadow-card flex flex-col z-[10000] overflow-hidden transition-all duration-300 animate-in fade-in slide-in-from-bottom-5">
        
        {/* Fixed Header */}
        <div className="flex-none">
          <ChatHeader 
            onClose={() => setIsOpen(false)} 
            onMinimize={() => setIsOpen(false)} 
          />
        </div>
        
        {/* Scrollable Message Area (flex: 1) */}
        <div 
          ref={scrollRef}
          className="flex-1 overflow-y-auto p-4 bg-slate-50/50 scroll-smooth flex flex-col"
        >
          <div className="flex-1" /> {/* Spacer to push messages down if few */}
          
          {messages.length === 0 && (
            <div className="flex flex-col items-center justify-center p-8 text-center space-y-4 animate-in fade-in duration-700">
              <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center text-primary-blue text-3xl">
                🏛️
              </div>
              <div>
                <h4 className="font-bold text-slate-800 text-lg leading-tight">Welcome to the London Boutique</h4>
                <p className="text-slate-500 text-sm mt-2">I am your concierge. Ask me about our collection or blood donation events.</p>
              </div>
            </div>
          )}

          {messages.map((m) => (
            <MessageBubble key={m.id} message={m} />
          ))}
          
          {isTyping && <TypingIndicator />}
        </div>

        {/* Fixed Footer Stack */}
        <div className="flex-none">
          <div className="px-4 py-2 bg-white/80 backdrop-blur-sm">
            <SmartStarters onSelect={handleSendMessage} />
          </div>
          <ChatInput onSend={handleSendMessage} disabled={isTyping} />
        </div>
      </div>
    </>
  );
}

export default App;
