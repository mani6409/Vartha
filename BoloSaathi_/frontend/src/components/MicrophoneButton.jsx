import React, { useEffect, useRef } from 'react';
import { useSpeechRecognition } from '../hooks/useSpeechRecognition';

export default function MicrophoneButton({ language, onResult, listening, setListening, disabled }) {
  const { transcript, listening: active, start, stop, error } = useSpeechRecognition(language);
  const sentRef = useRef('');

  useEffect(() => {
    setListening(active);
  }, [active, setListening]);

  useEffect(() => {
    if (!active && transcript && transcript !== sentRef.current) {
      sentRef.current = transcript;
      onResult(transcript.trim());
    }
  }, [active, transcript, onResult]);

  const toggle = () => {
    if (disabled) return;
    if (active) {
      stop();
    } else {
      sentRef.current = '';
      start();
    }
  };

  return (
    <div className="mt-4 flex flex-col items-center gap-2">
      <button type="button" onClick={toggle} disabled={disabled}
        aria-label={active ? 'Stop voice input' : 'Start voice input'}
        className={`flex items-center justify-center w-20 h-20 rounded-full text-2xl text-white ${active ? 'bg-red-500' : 'bg-green-600'} disabled:opacity-50`}>
        {active ? '■' : '🎤'}
      </button>
      {error && <p className="text-xs text-amber-700 text-center">{error}</p>}
      <p className="text-xs text-gray-500">{active ? 'Listening… tap to stop' : 'Tap the microphone to speak'}</p>
    </div>
  );
}
