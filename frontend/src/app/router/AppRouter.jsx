import React from "react";
import { Link, Navigate, Route, Routes } from "react-router-dom";
import { Compass } from "lucide-react";
import { useAuth } from "../providers/useAuth.js";
import AppShell from "../layouts/AppShell.jsx";
import Button from "../../components/ui/Button.jsx";
import LoginPage from "../../features/auth/LoginPage.jsx";
import RegisterPage from "../../features/auth/RegisterPage.jsx";
import DashboardPage from "../../features/dashboard/DashboardPage.jsx";
import RepositoriesPage from "../../features/repositories/RepositoriesPage.jsx";
import RepositoryOverviewPage from "../../features/repositories/RepositoryOverviewPage.jsx";
import WorkspacePage from "../../features/ai-workspace/WorkspacePage.jsx";
import SettingsPage from "../../features/settings/SettingsPage.jsx";

function ProtectedRoute({ children }) {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return children;
}

function PublicOnlyRoute({ children }) {
  const { user } = useAuth();
  if (user) return <Navigate to="/" replace />;
  return children;
}

function NotFoundPage() {
  return (
    <div className="flex-1 flex items-center justify-center px-6">
      <div className="text-center max-w-xs">
        <div className="w-12 h-12 rounded-xl bg-surface-1 border border-border-subtle flex items-center justify-center mx-auto mb-4">
          <Compass size={20} className="text-accent-text" />
        </div>
        <p className="font-semibold text-[16px] text-primary">Page not found</p>
        <p className="text-[13px] text-secondary-text mt-1.5 leading-relaxed">
          The page you’re looking for doesn’t exist in CodePilot.
        </p>
        <Link to="/" className="inline-block mt-5">
          <Button>Back to overview</Button>
        </Link>
      </div>
    </div>
  );
}

export default function AppRouter() {
  return (
    <Routes>
      <Route
        path="/login"
        element={
          <PublicOnlyRoute>
            <LoginPage />
          </PublicOnlyRoute>
        }
      />
      <Route
        path="/register"
        element={
          <PublicOnlyRoute>
            <RegisterPage />
          </PublicOnlyRoute>
        }
      />

      <Route
        element={
          <ProtectedRoute>
            <AppShell />
          </ProtectedRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="repositories" element={<RepositoriesPage />} />
        <Route path="repositories/:projectId" element={<RepositoryOverviewPage />} />
        <Route path="workspace/:projectId" element={<WorkspacePage />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
    </Routes>
  );
}
