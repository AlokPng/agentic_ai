import { useState } from "react";

function Sidebar({ chats, setActiveChat, token, setToken }) {
  const [showMenu, setShowMenu] = useState(false);

  const logout = () => {
    localStorage.removeItem("token");
    setToken(null);
  };

  return (
    <div className="sidebar">

      {/* 🔥 TOP SECTION */}
      <div style={{ marginBottom: 20 }}>

        {token ? (
          <div
            style={{ display: "flex", alignItems: "center", cursor: "pointer" }}
            onClick={() => setShowMenu(!showMenu)}
          >
            <div
              style={{
                width: 36,
                height: 36,
                borderRadius: "50%",
                background: "#333",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              👤
            </div>

            <div style={{ marginLeft: 10 }}>User</div>
          </div>
        ) : (
          <button onClick={() => setToken(null)}>
            Login
          </button>
        )}

        {/* dropdown */}
        {showMenu && token && (
          <div style={{ marginTop: 10 }}>
            <div style={{ cursor: "pointer" }} onClick={logout}>
              🚪 Logout
            </div>
          </div>
        )}
      </div>

      {/* 🔥 CHAT LIST */}
      <h4>Chats</h4>

      {chats.map((c, i) => (
        <div
          key={i}
          className="chat-item"
          onClick={() => setActiveChat(i)}
        >
          {c.title || `Chat ${i + 1}`}
        </div>
      ))}

    </div>
  );
}

export default Sidebar;