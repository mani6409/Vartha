import React, { useEffect, useRef } from 'react';
import MessageBubble from './MessageBubble';

export default function ChatWindow({ messages }) {
  const bottomRef = useRef(null);
  useEffect(() => bottomRef.current?.scrollIntoView({ behavior: 'smooth' }), [messages]);
  return (
    <div className="flex flex-col space-y-2 mb-4 min-h-56 max-h-[55vh] overflow-y-auto p-3 bg-white rounded-xl shadow-sm">
      {messages.length === 0 && <p className="text-sm text-gray-500 text-center py-10">Ask about a government scheme by typing or using the microphone.</p>}
      {messages.map((msg, idx) => <MessageBubble key={idx} sender={msg.sender} text={msg.text} source_urls={msg.source_urls || []} />)}
      <div ref={bottomRef} />
    </div>
  );
}
