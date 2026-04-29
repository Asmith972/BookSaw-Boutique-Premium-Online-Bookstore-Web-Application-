import React from 'react';
import { Sparkles, HelpCircle, MessageSquare } from 'lucide-react';

interface SmartStartersProps {
  onSelect: (text: string) => void;
}

const starters = [
  { text: "Where is my order?", icon: <MessageSquare size={14} /> },
  { text: "Recommend a masterpiece", icon: <Sparkles size={14} /> },
  { text: "Tell me about returns", icon: <HelpCircle size={14} /> },
];

const SmartStarters: React.FC<SmartStartersProps> = ({ onSelect }) => {
  return (
    <div className="flex overflow-x-auto gap-2 w-full pb-1 scrollbar-hide">
      {starters.map((starter, index) => (
        <button
          key={index}
          onClick={() => onSelect(starter.text)}
          className="flex-shrink-0 flex items-center justify-center gap-1 px-3 py-1.5 bg-white border border-slate-200 hover:border-primary-blue hover:text-primary-blue rounded-full text-[11px] font-medium text-slate-500 transition-all shadow-[0_4px_10px_rgba(0,0,0,0.06)] active:shadow-none active:translate-y-0.5"
        >
          {starter.icon}
          {starter.text}
        </button>
      ))}
    </div>
  );
};

export default SmartStarters;
