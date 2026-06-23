import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";
import "../styles/auth.css";

function Login() {

  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const navigate = useNavigate();

  const login = async () => {

    try {

      const response = await api.post(
        "/login",
        {
          username,
          password
        }
      );

      console.log(response.data);

      if (response.data.authenticated) {

        localStorage.setItem(
          "user_id",
          response.data.user_id
        );

        alert(
          "Password Correct. Please complete biometric verification."
        );

        navigate("/verify", {
          state: {
            user_id: response.data.user_id,
            password: password
          }
        });
      }

    } catch (error) {

      console.error(error);

      if (error.response) {
        console.log(error.response.data);
      }

      alert("Login Failed");
    }
  };

  return (

    <div className="auth-container">

      <div className="auth-card">

        <h1 className="auth-title">
          Keystroke Biometrics
        </h1>

        <input
          className="auth-input"
          type="text"
          placeholder="Username"
          value={username}
          onChange={(e) =>
            setUsername(e.target.value)
          }
        />

        <input
          className="auth-input"
          type="password"
          placeholder="Password"
          value={password}
          onChange={(e) =>
            setPassword(e.target.value)
          }
        />

        <button
          className="auth-btn"
          onClick={login}
        >
          Login
        </button>

        <p
          style={{
            marginTop: "20px",
            textAlign: "center"
          }}
        >
          Don't have an account?{" "}
          <Link
            to="/register"
            style={{
              color: "#2563eb",
              textDecoration: "none",
              fontWeight: "600"
            }}
          >
            Register here
          </Link>
        </p>

      </div>

    </div>

  );
}

export default Login;