import { useState, useEffect, useRef, useCallback } from 'react';

export function useSpeechRecognition(language = 'en') {
  const [transcript, setTranscript] = useState('');
  const [listening, setListening] = useState(false);
  const [error, setError] = useState(null);
  const recognitionRef = useRef(null);

  const locale = language === 'hi' ? 'hi-IN' : language === 'hi-en' ? 'hi-IN' : 'en-IN';

  useEffect(() => {
    if (typeof window === 'undefined') return undefined;
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Speech recognition is not supported in this browser. Please type your question.');
      return undefined;
    }
    const recognizer = new SpeechRecognition();
    recognizer.continuous = false;
    recognizer.interimResults = false;
    recognizer.lang = locale;
    recognizer.onresult = (event) => {
      const result = event.results?.[0]?.[0]?.transcript || '';
      setTranscript(result);
    };
    recognizer.onerror = (event) => setError(event.error || 'Speech recognition failed');
    recognizer.onend = () => setListening(false);
    recognitionRef.current = recognizer;
    return () => {
      try { recognizer.abort(); } catch (_) {}
      recognitionRef.current = null;
    };
  }, [locale]);

  const start = useCallback(() => {
    if (!recognitionRef.current || listening) return;
    try {
      setTranscript('');
      setError(null);
      recognitionRef.current.start();
      setListening(true);
    } catch (err) {
      setError(err.message || 'Could not start microphone');
      setListening(false);
    }
  }, [listening]);

  const stop = useCallback(() => {
    if (!recognitionRef.current || !listening) return;
    try { recognitionRef.current.stop(); } catch (_) {}
  }, [listening]);

  return { transcript, listening, error, start, stop };
}
