import React, { useState } from 'react';

export default function ChatInput({ onSend, disabled }) {
  const [value, setValue] = useState('');
  const submit = (event) => {
    event.preventDefault();
    const message = value.trim();
    if (!message || disabled) return;
    onSend(message);
    setValue('');
  };
  return (
    <form onSubmit={submit} className="flex gap-2 mt-4">
      <input value={value} onChange={(event) => setValue(event.target.value)}
        placeholder="Type your question…" aria-label="Type your question"
        className="flex-1 min-w-0 rounded-lg border border-gray-300 bg-white px-4 py-3 text-sm"
        disabled={disabled} />
      <button type="submit" disabled={disabled || !value.trim()}
        className="rounded-lg bg-green-700 px-5 py-3 text-sm font-semibold text-white disabled:opacity-50">
        Send
      </button>
    </form>
  );
}
