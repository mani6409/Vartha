import React, { useMemo, useState } from 'react';
import Header from './components/Header';
import LanguageSelector from './components/LanguageSelector';
import MicrophoneButton from './components/MicrophoneButton';
import ChatWindow from './components/ChatWindow';
import ChatInput from './components/ChatInput';
import SuggestionChips from './components/SuggestionChips';
import VoiceStatus from './components/VoiceStatus';
import { postChat } from './services/api';
import { useSpeechSynthesis } from './hooks/useSpeechSynthesis';

export default function App() {
  const [language, setLanguage] = useState('en');
  const [messages, setMessages] = useState([]);
  const [listening, setListening] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [conversationId, setConversationId] = useState(() => `demo-${Date.now()}`);
  const { speak } = useSpeechSynthesis();

  const suggestions = useMemo(() => language.startsWith('hi') ? [
    'किसानों के लिए कौन सी सरकारी योजनाएँ हैं?',
    'फसल बीमा योजना के बारे में बताइए',
    'कौन से दस्तावेज़ चाहिए?',
    'आवेदन कैसे करें?',
  ] : [
    'Which government schemes are available for farmers?',
    'Tell me about crop insurance.',
    'What documents are required?',
    'How can I apply?',
  ], [language]);

  const handleSend = async (text) => {
    const message = (text || '').trim();
    if (!message || processing) return;
    setMessages((prev) => [...prev, { sender: 'user', text: message }]);
    setProcessing(true);
    try {
      const resp = await postChat({
        message,
        language,
        conversation_id: conversationId,
      });
      setMessages((prev) => [...prev, { sender: 'assistant', text: resp.reply, source_urls: resp.source_urls || [] }]);
    } catch (error) {
      setMessages((prev) => [...prev, { sender: 'assistant', text: 'I could not reach the server. Please check your connection and try again.' }]);
    } finally {
      setProcessing(false);
    }
  };

  const startNewChat = () => {
    setMessages([]);
    window.location.reload();
  };

  return (
    <div className="flex flex-col min-h-screen bg-gray-50">
      <Header />
      <main className="flex-1 overflow-y-auto p-4 max-w-4xl w-full mx-auto">
        <div className="flex justify-between items-center mb-4 gap-3">
          <LanguageSelector language={language} setLanguage={setLanguage} />
          <VoiceStatus listening={listening} processing={processing} />
          <button onClick={startNewChat} className="text-sm text-green-700 underline">New chat</button>
        </div>
        <ChatWindow messages={messages} />
        <ChatInput onSend={handleSend} disabled={processing} />
        <SuggestionChips suggestions={suggestions} onSelect={handleSend} />
        <MicrophoneButton
          language={language}
          onResult={handleSend}
          listening={listening}
          setListening={setListening}
          disabled={processing}
        />
        {messages.filter(m => m.sender === 'assistant').slice(-1).map((m, i) => (
          <button key={i} onClick={() => speak(m.text, language === 'hi' ? 'hi-IN' : 'en-IN')}
            className="block mx-auto mt-3 text-sm text-green-700 underline">
            Listen to latest answer
          </button>
        ))}
      </main>
    </div>
  );
}
