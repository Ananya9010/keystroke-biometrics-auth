import { useNavigate } from "react-router-dom";

function Dashboard() {

  const navigate = useNavigate();

  const logout = () => {

    localStorage.removeItem("user_id");

    navigate("/login");
  };

  return (
    <div
      style={{
        width: "500px",
        margin: "50px auto",
        padding: "25px",
        border: "1px solid #ccc",
        borderRadius: "10px"
      }}
    >

      <h1>Keystroke Biometrics Dashboard</h1>

      <br />

      <button
        onClick={() => navigate("/enroll")}
      >
        Start Enrollment
      </button>

      <br /><br />

      <button
        onClick={logout}
      >
        Logout
      </button>

    </div>
  );
}

export default Dashboard;