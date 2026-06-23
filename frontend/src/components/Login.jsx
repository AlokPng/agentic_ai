import { useState } from "react";
import axios from "axios";

function Login({ setToken }) {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [isSignup, setIsSignup] = useState(false);

  const handleSubmit = async () => {
    try {
      if (isSignup) {
        await axios.post("http://127.0.0.1:8000/api/signup/", {
          username,
          password,
        });

        alert("Account created! Please login.");
        setIsSignup(false);
      } else {
        const res = await axios.post("http://127.0.0.1:8000/api/login/", {
          username,
          password,
        });

        localStorage.setItem("token", res.data.access);
        setToken(res.data.access);
      }
    } catch (e) {
      alert("Something went wrong");
      console.error(e);
    }
  };

  return (
    <div className="login-page">
      <div className="login-card">

        <div className="logo">AI</div>

        <h2>{isSignup ? "Create account" : "Welcome back"}</h2>
        <p className="sub">
          {isSignup
            ? "Start your AI pipeline journey"
            : "Login to your workspace"}
        </p>

        <input
          placeholder="username"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <input
          type="password"
          placeholder="••••••••"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button onClick={handleSubmit}>
          {isSignup ? "Sign up →" : "Sign in →"}
        </button>

        <p className="footer">
          {isSignup ? "Already have an account?" : "No account?"}
          <span onClick={() => setIsSignup(!isSignup)}>
            {isSignup ? " Login" : " Sign up"}
          </span>
        </p>

      </div>
    </div>
  );
}

export default Login;