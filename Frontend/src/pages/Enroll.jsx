import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

function Enroll() {
  const navigate = useNavigate();

  const user_id = localStorage.getItem("user_id");
  const password = localStorage.getItem("password");

  const [text, setText] = useState("");
  const [events, setEvents] = useState([]);
  const [samples, setSamples] = useState([]);

  if (!user_id) {
    return <h2>Invalid Access - Please Register Again</h2>;
  }

  const handleKeyDown = (e) => {
    setEvents((prev) => [
      ...prev,
      { key: e.key, type: "down", time: Date.now() },
    ]);
  };

  const handleKeyUp = (e) => {
    setEvents((prev) => [
      ...prev,
      { key: e.key, type: "up", time: Date.now() },
    ]);
  };

  const saveSample = () => {
    if (samples.length >= 10) return;

    setSamples((prev) => [...prev, events]);
    setEvents([]);
    setText("");
  };

  const submitSamples = async () => {
    if (samples.length < 10) {
      alert("Need 10 samples");
      return;
    }

    try {
      const payload = {
        user_id: Number(user_id),
        sample_json: JSON.stringify(samples) // ✅ REQUIRED FORMAT
      };

      const res = await api.post("/save-sample", payload);

      await api.get(`/build-template/${res.data.sample_id}`);

      alert("Enrollment Completed");

      localStorage.clear();

      navigate("/");

    } catch (err) {
      console.log(err.response?.data);
      alert("Submission Failed");
    }
  };

  return (
    <div>
      <h2>Enroll</h2>

      <textarea
        value={text}
        onChange={(e) => setText(e.target.value)}
        onKeyDown={handleKeyDown}
        onKeyUp={handleKeyUp}
      />

      <button onClick={saveSample}>
        Save Sample
      </button>

      <button onClick={submitSamples}>
        Submit 10 Samples
      </button>

      <p>{samples.length}/10</p>
    </div>
  );
}

export default Enroll;