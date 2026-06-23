import { useState } from "react";
import axios from "axios";

import Sidebar from "./components/Sidebar";
import ChatBox from "./components/ChatBox";
import InputBox from "./components/InputBox";
import Login from "./components/Login";

function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  const [chats, setChats] = useState([
    { messages: [], title: "New Chat" },
  ]);
  const [activeChat, setActiveChat] = useState(0);
  const [loading, setLoading] = useState(false);

  // 🔐 if not logged in → show login
  if (!token) {
    return <Login setToken={setToken} />;
  }

  const currentMessages = chats[activeChat].messages;

  const updateMessages = (msgs) => {
    const updated = [...chats];
    updated[activeChat].messages = msgs;
    setChats(updated);
  };

  // 🚀 send message
  const sendMessage = async (text) => {
    const newMsgs = [...currentMessages, { role: "user", content: text }];
    updateMessages(newMsgs);

    setLoading(true);

    try {
      const res = await axios.post(
        "http://127.0.0.1:8000/api/chat/",
        { message: text },
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const botMsg = {
        role: "assistant",
        content: res.data.reply,
        data: res.data.data,
      };

      updateMessages([...newMsgs, botMsg]);

    } catch (e) {
      console.error("API ERROR:", e);

      // 🔥 handle token expiry / invalid token
      if (e.response?.status === 401) {
        localStorage.removeItem("token");
        setToken(null); // auto redirect to login
      }
    }

    setLoading(false);
  };

  // 🔁 regenerate last user query
  const regenerate = () => {
    const lastUser = [...currentMessages]
      .reverse()
      .find((m) => m.role === "user");

    if (lastUser) sendMessage(lastUser.content);
  };

  return (
    <div className="app">
      <Sidebar
        chats={chats}
        setActiveChat={setActiveChat}
        token={token}
        setToken={setToken} // 🔥 needed for logout
      />

      <div className="main">
        <ChatBox
          messages={currentMessages}
          loading={loading}
          onRegenerate={regenerate}
        />
        <InputBox onSend={sendMessage} />
      </div>
    </div>
  );
}

export default App;