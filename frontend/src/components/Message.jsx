import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useState, useEffect } from "react";

function Message({ msg, onRegenerate }) {
  const isUser = msg.role === "user";
  const [displayText, setDisplayText] = useState("");

  // 🔥 typing effect
  useEffect(() => {
    if (!isUser) {
      let i = 0;
      const interval = setInterval(() => {
        setDisplayText(msg.content.slice(0, i));
        i++;
        if (i > msg.content.length) clearInterval(interval);
      }, 8);
      return () => clearInterval(interval);
    } else {
      setDisplayText(msg.content);
    }
  }, [msg.content]);

  const copyText = () => {
    navigator.clipboard.writeText(msg.content);
  };

  // 🔥 FIX: move logic OUTSIDE JSX
  const columns = Object.keys(msg.data?.preview || {});
  const rows = columns.length
    ? msg.data.preview[columns[0]].length
    : 0;

  return (
    <div className={`message ${isUser ? "user" : "bot"}`}>
      <div className={`bubble ${isUser ? "user" : "bot"}`}>

        {/* 🧠 TEXT */}
        <ReactMarkdown remarkPlugins={[remarkGfm]}>
          {displayText}
        </ReactMarkdown>

        {/* ============================= */}
        {/* 🔥 DATASET PREVIEW TABLE */}
        {/* ============================= */}
        {msg.data?.preview && (
          <div style={{ marginTop: 12, overflowX: "auto" }}>
            <table
              style={{
                width: "100%",
                borderCollapse: "collapse",
                fontSize: "12px",
              }}
            >
              <thead>
                <tr>
                  {columns.map((key) => (
                    <th
                      key={key}
                      style={{
                        borderBottom: "1px solid #333",
                        padding: "6px",
                        textAlign: "left",
                      }}
                    >
                      {key}
                    </th>
                  ))}
                </tr>
              </thead>

              <tbody>
                {Array.from({ length: rows }).map((_, rowIdx) => (
                  <tr key={rowIdx}>
                    {columns.map((col) => (
                      <td
                        key={col}
                        style={{
                          padding: "6px",
                          color: "#aaa",
                        }}
                      >
                        {typeof msg.data.preview[col][rowIdx] === "number"
                          ? msg.data.preview[col][rowIdx].toFixed(3)
                          : msg.data.preview[col][rowIdx]}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* ============================= */}
        {/* 🔥 DOWNLOAD BUTTON */}
        {/* ============================= */}
        {msg.data?.file_url && (
          <div style={{ marginTop: 10 }}>
            <a
              href={msg.data.file_url}
              target="_blank"
              style={{ color: "#4ea1ff" }}
            >
              📥 Download Dataset
            </a>
          </div>
        )}

        {/* ============================= */}
        {/* 🔥 EDA SUMMARY TABLE */}
        {/* ============================= */}
        {msg.data?.summary && (
          <div style={{ marginTop: 14 }}>
            <div style={{ fontSize: 13, marginBottom: 8, color: "#aaa" }}>
              📊 EDA Summary
            </div>

            <div style={{ overflowX: "auto" }}>
              <table
                style={{
                  width: "100%",
                  borderCollapse: "collapse",
                  fontSize: "12px",
                  background: "#111",
                  borderRadius: 8,
                }}
              >
                <thead>
                  <tr style={{ borderBottom: "1px solid #333" }}>
                    <th style={{ padding: 8 }}>Column</th>
                    <th>Mean</th>
                    <th>Std</th>
                    <th>Min</th>
                    <th>Max</th>
                    <th>Unique</th>
                    <th>Top</th>
                  </tr>
                </thead>

                <tbody>
                  {Object.entries(msg.data.summary).map(([col, stats]) => (
                    <tr key={col} style={{ borderBottom: "1px solid #222" }}>
                      <td style={{ padding: 8, fontWeight: "500" }}>{col}</td>
                      <td>{stats.mean ?? "-"}</td>
                      <td>{stats.std ?? "-"}</td>
                      <td>{stats.min ?? "-"}</td>
                      <td>{stats.max ?? "-"}</td>
                      <td>{stats.unique ?? "-"}</td>
                      <td style={{ color: "#aaa" }}>{stats.top ?? "-"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* ============================= */}
        {/* 🔥 EDA PLOT */}
        {/* ============================= */}
        {msg.data?.plot_url && (
          <div style={{ marginTop: 14 }}>
            <img
              src={`http://127.0.0.1:8000/${msg.data.plot_url}`}
              alt="EDA Plot"
              style={{
                width: "100%",
                borderRadius: 10,
                border: "1px solid #222",
              }}
            />
          </div>
        )}

        {/* ============================= */}
        {/* 🔥 PREPROCESS STEPS */}
        {/* ============================= */}
        {msg.data?.steps && (
          <div style={{ marginTop: 12 }}>
            <div style={{ fontSize: 13, color: "#aaa", marginBottom: 6 }}>
              🧹 Preprocessing Steps
            </div>

            <ul style={{ fontSize: 12, paddingLeft: 16 }}>
              {msg.data.steps.map((step, i) => (
                <li key={i} style={{ marginBottom: 4 }}>
                  ✔ {step}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* ============================= */}
        {/* 🔥 ACTIONS */}
        {/* ============================= */}
        {!isUser && (
          <div style={{ marginTop: 10, fontSize: 12, color: "#888" }}>
            <span
              style={{ cursor: "pointer", marginRight: 12 }}
              onClick={copyText}
            >
              📋 Copy
            </span>
            <span style={{ cursor: "pointer" }} onClick={onRegenerate}>
              🔁 Regenerate
            </span>
          </div>
        )}

      </div>
    </div>
  );
}

export default Message;