import React from 'react';

const TypingIndicator: React.FC = () => {
  return (
    <div className="flex items-center space-x-1 px-4 py-3 bg-primary-light rounded-2xl rounded-bl-none w-fit">
      <div className="typing-dot" style={{ animationDelay: '0ms' }}></div>
      <div className="typing-dot" style={{ animationDelay: '150ms' }}></div>
      <div className="typing-dot" style={{ animationDelay: '300ms' }}></div>
    </div>
  );
};

export default TypingIndicator;
