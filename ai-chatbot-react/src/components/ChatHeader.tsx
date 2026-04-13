import React from 'react';
import { X, Minus, Bot } from 'lucide-react';

interface ChatHeaderProps {
  onClose: () => void;
  onMinimize: () => void;
}

const ChatHeader: React.FC<ChatHeaderProps> = ({ onClose, onMinimize }) => {
  return (
    <div className="bg-primary-blue p-4 flex items-center justify-between rounded-t-[15px] shadow-md relative z-10">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-white/20 backdrop-blur-md rounded-full flex items-center justify-center border border-white/30">
          <Bot className="text-white" size={24} />
        </div>
        <div>
          <h3 className="text-white font-bold text-sm leading-tight">AI Concierge</h3>
          <div className="flex items-center gap-1.5">
            <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse shadow-[0_0_8px_rgba(74,222,128,0.5)]"></span>
            <span className="text-blue-100 text-[10px] font-medium tracking-wide">Always Online</span>
          </div>
        </div>
      </div>
      <div className="flex items-center gap-1">
        <button 
          onClick={onMinimize}
          className="p-1.5 hover:bg-white/10 rounded-md transition-colors text-blue-100"
        >
          <Minus size={18} />
        </button>
        <button 
          onClick={onClose}
          className="p-1.5 hover:bg-red-400/20 rounded-md transition-colors text-blue-100 hover:text-red-200"
        >
          <X size={18} />
        </button>
      </div>
    </div>
  );
};

export default ChatHeader;
