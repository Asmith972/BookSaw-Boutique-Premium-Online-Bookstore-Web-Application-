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
    <div className="flex flex-wrap gap-2 mb-3">
      {starters.map((starter, index) => (
        <button
          key={index}
          onClick={() => onSelect(starter.text)}
          className="flex items-center gap-1.5 px-3 py-1.5 bg-white border border-slate-200 hover:border-primary-blue hover:text-primary-blue rounded-full text-xs font-medium text-slate-600 transition-all active:scale-95 shadow-sm"
        >
          {starter.icon}
          {starter.text}
        </button>
      ))}
    </div>
  );
};

export default SmartStarters;
