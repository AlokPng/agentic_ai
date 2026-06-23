import { useEffect, useRef } from "react";
import Message from "./Message";

function ChatBox({ messages, loading, onRegenerate }) {
  const endRef = useRef();

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  return (
    <div className="chat">
      {messages.map((msg, i) => (
        <Message key={i} msg={msg} onRegenerate={onRegenerate} />
      ))}

      {loading && <div>🤖 Thinking...</div>}

      <div ref={endRef} />
    </div>
  );
}

export default ChatBox;