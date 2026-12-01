import React from 'react';

export default function SuggestionChips({ suggestions, onSelect }) {
  return (
    <div className="flex flex-wrap gap-2 mt-4 justify-center">
      {suggestions.map((s, idx) => (
        <button
          key={idx}
          onClick={() => onSelect(s)}
          className="bg-green-100 text-green-800 px-3 py-1 rounded-full hover:bg-green-200"
        >
          {s}
        </button>
      ))}
    </div>
  );
}
