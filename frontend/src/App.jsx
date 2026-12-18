import { BrowserRouter, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import { AdminAuthProvider } from "./context/AdminAuthContext";
import Navbar from "./components/Navbar";
import Footer from "./components/Footer";
import ProtectedAdminRoute from "./components/ProtectedAdminRoute";
import HomePage from "./pages/HomePage";
import RoutesPage from "./pages/RoutesPage";
import GlobalTrackingPage from "./pages/GlobalTrackingPage";
import NearbyBusesPage from "./pages/NearbyBusesPage";
import {
  PassengerAlertsPage,
  PassengerLoginPage,
  PassengerRegisterPage,
} from "./pages/PassengerAuthPage";
import AdminLoginPage from "./pages/AdminLoginPage";
import AdminLayout from "./pages/AdminLayout";
import AdminDashboardPage from "./pages/AdminDashboardPage";
import AdminBusesPage from "./pages/AdminBusesPage";
import AdminRoutesPage from "./pages/AdminRoutesPage";
import AdminSchedulesPage from "./pages/AdminSchedulesPage";
import AdminGpsDevicesPage from "./pages/AdminGpsDevicesPage";
import AdminGpsMonitorPage from "./pages/AdminGpsMonitorPage";
import AdminNotificationsPage from "./pages/AdminNotificationsPage";

export default function App() {
  return (
    <AuthProvider>
      <AdminAuthProvider>
        <BrowserRouter>
          <div style={{ minHeight: "100vh", display: "flex", flexDirection: "column" }}>
            <Navbar />
            <div style={{ flex: 1 }}>
              <Routes>
                <Route path="/" element={<HomePage />} />
                <Route path="/routes" element={<RoutesPage />} />
                <Route path="/track" element={<GlobalTrackingPage />} />
                <Route path="/nearby" element={<NearbyBusesPage />} />
                <Route path="/login" element={<PassengerLoginPage />} />
                <Route path="/register" element={<PassengerRegisterPage />} />
                <Route path="/alerts" element={<PassengerAlertsPage />} />

                <Route path="/admin/login" element={<AdminLoginPage />} />
                <Route
                  path="/admin"
                  element={
                    <ProtectedAdminRoute>
                      <AdminLayout />
                    </ProtectedAdminRoute>
                  }
                >
                  <Route path="dashboard" element={<AdminDashboardPage />} />
                  <Route
                    path="buses"
                    element={
                      <ProtectedAdminRoute permission="buses:read">
                        <AdminBusesPage />
                      </ProtectedAdminRoute>
                    }
                  />
                  <Route
                    path="routes"
                    element={
                      <ProtectedAdminRoute permission="routes:read">
                        <AdminRoutesPage />
                      </ProtectedAdminRoute>
                    }
                  />
                  <Route
                    path="schedules"
                    element={
                      <ProtectedAdminRoute permission="schedules:read">
                        <AdminSchedulesPage />
                      </ProtectedAdminRoute>
                    }
                  />
                  <Route
                    path="gps"
                    element={
                      <ProtectedAdminRoute permission="gps:read">
                        <AdminGpsMonitorPage />
                      </ProtectedAdminRoute>
                    }
                  />
                  <Route
                    path="devices"
                    element={
                      <ProtectedAdminRoute permission="gps:read">
                        <AdminGpsDevicesPage />
                      </ProtectedAdminRoute>
                    }
                  />
                  <Route
                    path="notifications"
                    element={
                      <ProtectedAdminRoute permission="notifications:read">
                        <AdminNotificationsPage />
                      </ProtectedAdminRoute>
                    }
                  />
                </Route>
              </Routes>
            </div>
            <Footer />
          </div>
        </BrowserRouter>
      </AdminAuthProvider>
    </AuthProvider>
  );
}
