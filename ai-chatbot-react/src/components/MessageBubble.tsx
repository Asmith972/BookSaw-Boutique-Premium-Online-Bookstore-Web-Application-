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
        "flex w-[90%] mx-auto mb-6 animate-in fade-in slide-in-from-bottom-2 duration-400",
        isUser ? "justify-end" : "justify-start"
      )}
    >
      <div
        className={cn(
          "max-w-full px-5 py-4 rounded-2xl text-sm leading-relaxed shadow-sm box-border overflow-hidden",
          isUser
            ? "bg-primary-blue text-white rounded-br-none"
            : "bg-white text-slate-700 rounded-bl-none border border-slate-100/50 chat-center-text"
        )}
      >
        <div className="prose prose-sm max-w-none prose-slate">
          {renderContent(message.content)}
        </div>
        <div 
          className={cn(
            "text-[9px] mt-2 opacity-50 font-boutique uppercase tracking-tighter",
            isUser ? "text-right text-blue-50" : "text-left text-slate-400"
          )}
        >
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </div>
      </div>
    </div>
  );
};

export default MessageBubble;
