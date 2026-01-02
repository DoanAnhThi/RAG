import React, { useState } from 'react';
import './App.css';
import ChatInterface from './components/ChatInterface';
import UploadDocument from './components/UploadDocument';

function App() {
  const [activeTab, setActiveTab] = useState('chat');

  return (
    <div className="App">
      <header className="App-header">
        <h1>RAG Document Assistant</h1>
        <div className="tab-buttons">
          <button
            className={activeTab === 'chat' ? 'active' : ''}
            onClick={() => setActiveTab('chat')}
          >
            Chat
          </button>
          <button
            className={activeTab === 'upload' ? 'active' : ''}
            onClick={() => setActiveTab('upload')}
          >
            Upload Documents
          </button>
        </div>
      </header>

      <main className="App-main">
        {activeTab === 'chat' && <ChatInterface />}
        {activeTab === 'upload' && <UploadDocument />}
      </main>
    </div>
  );
}

export default App;
