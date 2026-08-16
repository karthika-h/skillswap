import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AuthProvider } from './context/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import Login from './pages/Login'
import Matches from './pages/Matches'
import Profile from './pages/Profile'
import StudentProfile from './pages/StudentProfile'
import Requests from './pages/Requests'
import Sessions from './pages/Sessions'
import Leaderboard from './pages/Leaderboard'

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>

          {/* LOGIN */}
          <Route path="/login" element={<Login />} />

          {/* PROTECTED PAGES */}
          <Route
            element={
              <ProtectedRoute>
                <Layout />
              </ProtectedRoute>
            }
          >
            {/* MATCHES */}
            <Route path="/" element={<Matches />} />

            {/* MY PROFILE */}
            <Route path="/profile" element={<Profile />} />

            {/* OTHER STUDENT PROFILE */}
            <Route path="/profile/:id" element={<StudentProfile />} />

            {/* REQUESTS */}
            <Route path="/requests" element={<Requests />} />

            {/* SESSIONS */}
            <Route path="/sessions" element={<Sessions />} />

            {/* LEADERBOARD */}
            <Route path="/leaderboard" element={<Leaderboard />} />
          </Route>

        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}