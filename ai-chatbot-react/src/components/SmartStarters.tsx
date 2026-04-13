import React from 'react';
import { Sparkles, HelpCircle, MessageSquare } from 'lucide-react';

interface SmartStartersProps {
  onSelect: (text: string) => void;
}

const starters = [
  { text: "How does this work?", icon: <HelpCircle size={14} /> },
  { text: "Contact Support", icon: <MessageSquare size={14} /> },
  { text: "Tell me about Rakta-Setu", icon: <Sparkles size={14} /> },
];

const SmartStarters: React.FC<SmartStartersProps> = ({ onSelect }) => {
  return (
    <div className="grid grid-cols-2 gap-2 w-full max-w-[90%] mx-auto">
      {starters.map((starter, index) => (
        <button
          key={index}
          onClick={() => onSelect(starter.text)}
          className="flex items-center justify-center gap-1.5 px-2 py-2 bg-white border border-slate-100/80 hover:border-primary-blue hover:text-primary-blue rounded-xl text-[10px] font-boutique text-slate-500 transition-all active:scale-95 shadow-sm whitespace-nowrap overflow-hidden text-ellipsis"
        >
          {starter.icon}
          {starter.text}
        </button>
      ))}
    </div>
  );
};

export default SmartStarters;
