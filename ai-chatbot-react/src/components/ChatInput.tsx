import React, { useState, useRef, useEffect } from 'react';
import { Send, Mic } from 'lucide-react';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';
import { cn } from '../lib/utils';
import { toast } from 'sonner';

interface ChatInputProps {
  onSend: (text: string) => void;
  disabled?: boolean;
}

const ChatInput: React.FC<ChatInputProps> = ({ onSend, disabled }) => {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  
  // Track previous finalized text to append interim updates non-destructively
  const committedTextRef = useRef("");

  const { isListening, startListening, stopListening } = useSpeechRecognition({
    onResult: (resultText, isFinal) => {
      // Create a smooth rolling text entry experience
      const newText = committedTextRef.current 
        ? committedTextRef.current + " " + resultText 
        : resultText;
        
      setText(newText.trim());
      
      // If the browser finalized the sentence block, commit it
      if (isFinal) {
        committedTextRef.current = newText.trim();
      }
    },
    onError: (err) => {
      toast.error(err || "Microphone not supported in this browser.");
      console.warn("Mic Error:", err);
    }
  });

  const handleSend = () => {
    if (text.trim() && !disabled) {
      onSend(text.trim());
      setText("");
      committedTextRef.current = ""; // Reset voice memory
      if (isListening) stopListening();
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Sync manual typing to committed memory so voice doesn't overwrite it
  const handleManualEdit = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    const newVal = e.target.value;
    setText(newVal);
    committedTextRef.current = newVal;
  };

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [text]);

  return (
    <div className="bg-transparent px-2 pb-6">
      <div className="relative flex items-center gap-2 bg-white/50 backdrop-blur-sm border border-slate-100 rounded-2xl px-4 py-3 transition-all shadow-[0_4px_15px_rgba(0,0,0,0.03)] focus-within:shadow-[0_0_15px_rgba(37,99,235,0.3)] focus-within:border-blue-400 focus-within:bg-white/80 w-[90%] mx-auto">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={handleManualEdit}
          onKeyDown={handleKeyDown}
          placeholder={isListening ? "Listening..." : "How can I help today?"}
          rows={1}
          disabled={disabled}
          className="flex-grow bg-transparent border-none focus:ring-0 text-sm py-1 resize-none max-h-32 text-slate-700 placeholder:text-slate-300 disabled:opacity-50 font-boutique"
        />
        <div className="flex items-center gap-2">
        {/* Voice Button */}
        <button
          type="button"
          onClick={isListening ? stopListening : startListening}
          className={cn(
            "p-2 rounded-full transition-all duration-300",
            isListening 
              ? "bg-primary-blue text-white animate-ripple-subtle scale-110" 
              : "text-slate-400 hover:text-primary-blue hover:bg-slate-50"
          )}
          title={isListening ? "Stop listening" : "Voice message"}
        >
          <Mic size={20} className={cn(isListening && "animate-pulse")} />
        </button>
          <button
            onClick={handleSend}
            disabled={!text.trim() || disabled}
            className="text-primary-blue disabled:text-slate-200 transition-all active:scale-90"
          >
            <Send size={20} strokeWidth={2.5} />
          </button>
        </div>
      </div>
    </div>
  );
};

export default ChatInput;
