import { Navigate } from "react-router-dom";
import { useAdminAuth } from "../context/AdminAuthContext";

export default function ProtectedAdminRoute({ children, permission = null }) {
  const { admin, loading, can } = useAdminAuth();

  if (loading) {
    return (
      <div className="container" style={{ padding: "64px 20px", textAlign: "center" }}>
        Verifying administrator session...
      </div>
    );
  }
  if (!admin) {
    return <Navigate to="/admin/login" replace />;
  }
  if (permission && !can(permission)) {
    return (
      <div className="container" style={{ padding: "48px 20px" }}>
        <div className="alert-banner error">
          Access denied for role <strong>{admin.role}</strong>. Required permission: {permission}.
        </div>
      </div>
    );
  }
  return children;
}
