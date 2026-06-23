import { BrowserRouter, Routes, Route } from "react-router-dom";

import Register from "./pages/Register";
import Login from "./pages/Login";
import Enroll from "./pages/Enroll";
import Dashboard from "./pages/Dashboard";
import Verify from "./pages/Verify";

function App() {

  return (

    <BrowserRouter>

      <Routes>

        <Route
          path="/"
          element={<Login />}
        />

        <Route
          path="/register"
          element={<Register />}
        />

        <Route
          path="/login"
          element={<Login />}
        />

        <Route
          path="/dashboard"
          element={<Dashboard />}
        />

        <Route
          path="/enroll"
          element={<Enroll />}
        />

        <Route
  path="/verify"
  element={<Verify />}
/>

      </Routes>

    </BrowserRouter>

  );
}

export default App;