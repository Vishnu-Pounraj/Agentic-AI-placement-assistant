import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import AnalyticsPage from "./pages/AnalyticsPage";
import AptitudeTestPage from "./pages/AptitudeTestPage";
import AuthPage from "./pages/AuthPage";
import BilingualChatPage from "./pages/BilingualChatPage";
import CompanyPrepPage from "./pages/CompanyPrepPage";
import DashboardPage from "./pages/DashboardPage";
import GamificationPage from "./pages/GamificationPage";
import JobMatcherPage from "./pages/JobMatcherPage";
import JobTrackerPage from "./pages/JobTrackerPage";
import LeaderboardPage from "./pages/LeaderboardPage";
import McqArenaPage from "./pages/McqArenaPage";
import MockInterviewPage from "./pages/MockInterviewPage";
import ProfilePage from "./pages/ProfilePage";
import ResumeLabPage from "./pages/ResumeLabPage";
import RoadmapPage from "./pages/RoadmapPage";

export default function App() {
  return (
    <Routes>
      <Route path="/auth" element={<AuthPage />} />
      <Route
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route path="/" element={<DashboardPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/resumes" element={<ResumeLabPage />} />
        <Route path="/jobs" element={<JobMatcherPage />} />
        <Route path="/roadmap" element={<RoadmapPage />} />
        <Route path="/mcq" element={<McqArenaPage />} />
        <Route path="/aptitude" element={<AptitudeTestPage />} />
        <Route path="/company" element={<CompanyPrepPage />} />
        <Route path="/interview" element={<MockInterviewPage />} />
        <Route path="/chat" element={<BilingualChatPage />} />
        <Route path="/gamification" element={<GamificationPage />} />
        <Route path="/leaderboard" element={<LeaderboardPage />} />
        <Route path="/tracker" element={<JobTrackerPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
