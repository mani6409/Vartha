import React from 'react';

export default function VoiceStatus({ listening, processing }) {
  return (
    <div className="flex items-center space-x-2">
      {listening && <span className="text-red-500">Listening...</span>}
      {processing && <span className="text-blue-500">Processing...</span>}
    </div>
  );
}
