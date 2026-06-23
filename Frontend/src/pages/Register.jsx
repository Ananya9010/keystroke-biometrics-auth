import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

function Register() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const navigate = useNavigate();

  const register = async () => {
    try {
      const response = await api.post("/register", {
        username,
        password,
      });

      const user_id = response.data.user_id;

      alert("Registration Successful");

      // ✅ SAFE STORAGE
      localStorage.setItem("user_id", user_id);
      localStorage.setItem("password", password);

      navigate("/enroll");

    } catch (error) {
      console.log(error.response?.data);
      alert(error.response?.data?.detail || "Registration Failed");
    }
  };

  return (
    <div>
      <h2>Register</h2>

      <input
        placeholder="Username"
        onChange={(e) => setUsername(e.target.value)}
      />

      <input
        type="password"
        placeholder="Password"
        onChange={(e) => setPassword(e.target.value)}
      />

      <button onClick={register}>
        Register
      </button>
    </div>
  );
}

export default Register;