import React from 'react';
import ReactMarkdown from 'react-markdown';
import type { Message } from '../types/chat';
import { ExternalLink } from 'lucide-react';
import { cn } from '../lib/utils';

interface MessageBubbleProps {
  message: Message;
}

const MessageBubble: React.FC<MessageBubbleProps> = ({ message }) => {
  const isUser = message.role === 'user';

  // Helper to parse [[BUTTON: Label | URL]]
  const renderContent = (content: string) => {
    const parts = content.split(/(\[\[BUTTON:.*?\]\])/g);
    
    return parts.map((part, index) => {
      if (part.startsWith('[[BUTTON:') && part.endsWith(']]')) {
        const match = part.match(/\[\[BUTTON: (.*?) \| (.*?)\]\]/);
        if (match) {
          const [, label, url] = match;
          return (
            <div key={index} className="my-3 flex justify-center">
              <a
                href={url}
                target={url.startsWith('http') ? "_blank" : "_self"}
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-6 py-2.5 bg-white border-2 border-primary-blue text-primary-blue font-bold rounded-xl hover:bg-primary-blue hover:text-white transition-all transform active:scale-95 shadow-sm group"
              >
                {label}
                <ExternalLink size={16} className="group-hover:translate-x-0.5 group-hover:-translate-y-0.5 transition-transform" />
              </a>
            </div>
          );
        }
      }

      return (
        <ReactMarkdown
          key={index}
          components={{
            p: ({ children }) => <p className="m-0 mb-1 last:mb-0">{children}</p>,
            code: ({ ...props }) => (
              <code className="bg-black/10 rounded px-1 py-0.5 text-xs font-mono" {...props} />
            ),
            pre: ({ children }) => (
              <pre className="bg-slate-900 text-slate-100 rounded-lg p-3 my-2 overflow-x-auto text-xs font-mono">
                {children}
              </pre>
            ),
            ul: ({ children }) => <ul className="list-disc ml-4 my-2">{children}</ul>,
            ol: ({ children }) => <ol className="list-decimal ml-4 my-2">{children}</ol>,
          }}
        >
          {part}
        </ReactMarkdown>
      );
    });
  };

  return (
    <div
      className={cn(
        "flex w-[90%] mx-auto mb-5 animate-pop-in",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      <div className={cn("flex flex-col space-y-1 w-full", isUser ? "items-end" : "items-start")}>
        <div
          className={cn(
            "px-4 py-2.5 rounded-2xl shadow-sm max-w-[85%]",
            isUser
              ? "bg-blue-600 text-white rounded-tr-none"
              : "bg-white text-slate-700 rounded-tl-none border border-slate-100/50"
          )}
        >
          <div className={cn(
            "prose prose-sm max-w-none leading-relaxed font-light",
            isUser ? "prose-invert text-white prose-p:text-white" : "prose-slate"
          )}>
            {renderContent(message.content)}
          </div>
        </div>
        <span 
          className={cn(
            "text-[9px] uppercase tracking-wider font-medium text-slate-400",
            isUser ? "mr-1" : "ml-1"
          )}
        >
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </div>
  );
};

export default MessageBubble;
