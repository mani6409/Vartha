import React from 'react';

export default function LanguageSelector({ language, setLanguage }) {
  return (
    <label className="flex items-center gap-2 text-sm text-gray-700">
      <span>Language</span>
      <select value={language} onChange={(event) => setLanguage(event.target.value)}
        className="border rounded-lg p-2 bg-white">
        <option value="en">English</option>
        <option value="hi">हिन्दी</option>
      </select>
    </label>
  );
}
