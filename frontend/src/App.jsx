
import { BrowserRouter, Routes, Route } from "react-router-dom";

import { AuthProvider } from "./context/AuthContext";
import Login from "./features/auth/Login";
import ProtectedRoute from "./components/layout/ProtectedRoute";
import Businesses from "./features/businesses/Businesses";

import Sidebar from "./components/layout/Sidebar";
import Dashboard from "./pages/Dashboard";

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />

          <Route element={<ProtectedRoute />}>
            <Route
              path="/*"
              element={
                <div className="flex min-h-screen bg-[#f7f7f5]">
                  <Sidebar />

                  <main className="min-w-0 flex-1 p-8">
                    <Routes>
                      <Route path="/" element={<Dashboard />} />
                      <Route path="/businesses" element={<Businesses />} />
                      <Route
                        path="*"
                        element={
                          <h2 className="text-xl font-semibold">
                            Page coming soon
                          </h2>
                        }
                      />
                    </Routes>
                  </main>
                </div>
              }
            />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
