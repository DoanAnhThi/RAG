import React, { useEffect, useState } from 'react';
import './StreamingMessage.css';

const StreamingMessage = ({ text }) => {
  const [displayText, setDisplayText] = useState('');
  const [cursorVisible, setCursorVisible] = useState(true);

  useEffect(() => {
    setDisplayText(text);
  }, [text]);

  // Cursor blinking effect
  useEffect(() => {
    const interval = setInterval(() => {
      setCursorVisible(prev => !prev);
    }, 500);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="streaming-message">
      <div className="message-text">
        {displayText}
        <span className={`cursor ${cursorVisible ? 'visible' : ''}`}>|</span>
      </div>
      <div className="message-timestamp">
        Generating response...
      </div>
    </div>
  );
};

export default StreamingMessage;
