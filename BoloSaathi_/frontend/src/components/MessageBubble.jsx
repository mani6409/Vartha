import React from 'react';

export default function MessageBubble({ sender, text, source_urls = [] }) {
  const isUser = sender === 'user';
  const bg = isUser ? 'bg-blue-600 text-white' : 'bg-gray-100 text-gray-900';
  const align = isUser ? 'self-end' : 'self-start';
  return (
    <div className={`max-w-[90%] ${align} my-1`}>
      <div className={`rounded-xl p-3 whitespace-pre-wrap ${bg}`}>{text}</div>
      {!isUser && source_urls.length > 0 && (
        <div className="mt-1 text-xs">
          {source_urls.map((url) => <a key={url} href={url} target="_blank" rel="noreferrer" className="text-green-700 underline break-all">Official source</a>)}
        </div>
      )}
    </div>
  );
}
