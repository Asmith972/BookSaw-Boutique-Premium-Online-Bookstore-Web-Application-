import React, { useState, useRef, useEffect } from 'react';
import { Send, Mic, MicOff } from 'lucide-react';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';

interface ChatInputProps {
  onSend: (text: string) => void;
  disabled?: boolean;
}

const ChatInput: React.FC<ChatInputProps> = ({ onSend, disabled }) => {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  const { isListening, transcript, startListening, stopListening } = useSpeechRecognition();

  const handleSend = () => {
    if (text.trim() && !disabled) {
      onSend(text.trim());
      setText("");
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  // Sync transcript from speech
  useEffect(() => {
    if (transcript) {
      setText(prev => prev + (prev ? " " : "") + transcript);
    }
  }, [transcript]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = "auto";
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 120)}px`;
    }
  }, [text]);

  return (
    <div className="bg-white p-4 pt-2 border-t border-slate-100 rounded-b-[15px]">
      <div className="relative flex items-end gap-2 bg-slate-50 border border-slate-200 focus-within:border-primary-blue focus-within:ring-2 focus-within:ring-blue-500/10 rounded-xl px-3 py-2 transition-all">
        <textarea
          ref={textareaRef}
          value={text}
          onChange={(e) => setText(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={isListening ? "Listening..." : "Type your message..."}
          rows={1}
          disabled={disabled}
          className="flex-grow bg-transparent border-none focus:ring-0 text-sm py-1.5 resize-none max-h-32 text-slate-800 placeholder:text-slate-400 disabled:opacity-50"
        />
        <div className="flex items-center gap-1 mb-0.5">
          <button 
            type="button"
            onClick={isListening ? stopListening : startListening}
            className={`p-1.5 rounded-md transition-all ${
              isListening ? "text-red-500 bg-red-50 animate-pulse" : "text-slate-400 hover:text-slate-600 hover:bg-slate-100"
            }`}
          >
            {isListening ? <MicOff size={18} /> : <Mic size={18} />}
          </button>
          <button
            onClick={handleSend}
            disabled={!text.trim() || disabled}
            className="p-1.5 bg-primary-blue text-white rounded-lg hover:bg-blue-600 disabled:bg-slate-300 disabled:cursor-not-allowed transition-all shadow-sm active:scale-95"
          >
            <Send size={18} />
          </button>
        </div>
      </div>
      <p className="text-[10px] text-center text-slate-400 mt-2 font-medium uppercase tracking-wider">
        Speak or type to experience London's Finest Boutique
      </p>
    </div>
  );
};

export default ChatInput;
