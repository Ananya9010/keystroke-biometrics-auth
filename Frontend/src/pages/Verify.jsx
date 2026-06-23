import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import axios from "axios";

function Verify() {

    const navigate = useNavigate();
    const location = useLocation();

    const userId = Number(localStorage.getItem("user_id"));

    const [events, setEvents] = useState([]);
    const [text, setText] = useState("");

    const handleKeyDown = (e) => {

        setEvents(prev => [
            ...prev,
            {
                key: e.key,
                type: "down",
                time: Date.now()
            }
        ]);
    };

    const handleKeyUp = (e) => {

        setEvents(prev => [
            ...prev,
            {
                key: e.key,
                type: "up",
                time: Date.now()
            }
        ]);
    };

    const verifyUser = async () => {
      if (text !== "bedi123") {
       alert("Please type exactly: bedi123");
       return;
}

        try {

            console.log({
               user_id: userId,
               sample_json: JSON.stringify(events)
});
            const response = await axios.post(
                "http://127.0.0.1:8000/verify",
                {
                    user_id: userId,
                    sample_json: JSON.stringify(events)
                }
            );

            if (response.data.verified) {

                alert("Verification Successful");

                setEvents([]);
                setText("");

                navigate("/dashboard");

            } else {

                alert("Verification Failed");
            }

        } catch (error) {

            console.log(error);

            alert("Error during verification");
        }
    };

    return (

        <div>

            <h2>Type the following phrase:</h2>

            <h3>bedi123</h3>

            <input
                type="text"
                onKeyDown={handleKeyDown}
                onChange={(e) => setText(e.target.value)}
                onKeyDown={handleKeyDown}
                onKeyUp={handleKeyUp}
            />

            <br /><br />

            <button onClick={verifyUser}>
                Verify
            </button>

        </div>
    );
}

export default Verify;