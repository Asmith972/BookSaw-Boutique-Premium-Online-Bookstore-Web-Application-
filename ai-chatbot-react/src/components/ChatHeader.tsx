import React from 'react';
import { X, Minus, Bot } from 'lucide-react';

interface ChatHeaderProps {
  onClose: () => void;
  onMinimize: () => void;
}

const ChatHeader: React.FC<ChatHeaderProps> = ({ onClose, onMinimize }) => {
  return (
    <div className="bg-gradient-to-r from-blue-600/80 to-purple-600/80 backdrop-blur-[12px] p-4 flex items-center justify-between shadow-sm relative z-10">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-white/20 backdrop-blur-md rounded-full flex items-center justify-center border border-white/30 group transition-transform duration-300 hover:rotate-[5deg] relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/40 to-transparent -translate-x-full group-hover:animate-[shimmer_1.5s_infinite]"></div>
          <Bot className="text-white relative z-10" size={24} />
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
