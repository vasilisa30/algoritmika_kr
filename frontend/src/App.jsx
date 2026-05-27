import { Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import CoursePage from "./pages/CoursePage";
import TeacherDashboardPage from "./pages/TeacherDashboardPage";
import TeacherGroupPage from "./pages/TeacherGroupPage";
import TeacherStudentPage from "./pages/TeacherStudentPage";
import TeacherCoursePage from "./pages/TeacherCoursePage";
import TeacherAttendancePage from "./pages/TeacherAttendancePage";
import TeacherSchedulePage from "./pages/TeacherSchedulePage";
import TeacherGroupAnalyticsPage from "./pages/TeacherGroupAnalyticsPage";
import AdminDashboardPage from "./pages/admin/AdminDashboardPage";
import AdminStudentsPage from "./pages/admin/AdminStudentsPage";
import AdminStudentFormPage from "./pages/admin/AdminStudentFormPage";
import AdminTeachersPage from "./pages/admin/AdminTeachersPage";
import AdminTeacherFormPage from "./pages/admin/AdminTeacherFormPage";
import AdminCoursesPage from "./pages/admin/AdminCoursesPage";
import AdminCourseFormPage from "./pages/admin/AdminCourseFormPage";
import AdminGroupsPage from "./pages/admin/AdminGroupsPage";
import AdminGroupFormPage from "./pages/admin/AdminGroupFormPage";
import AdminEnrollmentsPage from "./pages/admin/AdminEnrollmentsPage";
import Layout from "./components/Layout";
import TeacherLayout from "./components/TeacherLayout";
import AdminLayout from "./components/AdminLayout";

function homeForRole(role) {
  if (role === "teacher") return "/teacher";
  if (role === "admin") return "/admin";
  return "/";
}

function StudentRoute({ children }) {
  const { token, role } = useAuth();
  if (!token) return <Navigate to="/login" replace />;
  if (role !== "student") return <Navigate to={homeForRole(role)} replace />;
  return children;
}

function TeacherRoute({ children }) {
  const { token, role } = useAuth();
  if (!token) return <Navigate to="/login" replace />;
  if (role !== "teacher") return <Navigate to={homeForRole(role)} replace />;
  return children;
}

function AdminRoute({ children }) {
  const { token, role } = useAuth();
  if (!token) return <Navigate to="/login" replace />;
  if (role !== "admin") return <Navigate to={homeForRole(role)} replace />;
  return children;
}

function AppRoutes() {
  const { token, role } = useAuth();

  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route
        path="/"
        element={
          <StudentRoute>
            <Layout />
          </StudentRoute>
        }
      >
        <Route index element={<DashboardPage />} />
        <Route path="courses/:courseId" element={<CoursePage />} />
      </Route>
      <Route
        path="/teacher"
        element={
          <TeacherRoute>
            <TeacherLayout />
          </TeacherRoute>
        }
      >
        <Route index element={<TeacherDashboardPage />} />
        <Route path="schedule" element={<TeacherSchedulePage />} />
        <Route path="groups/:groupName" element={<TeacherGroupPage />} />
        <Route path="groups/:groupName/analytics" element={<TeacherGroupAnalyticsPage />} />
        <Route path="groups/:groupName/attendance" element={<TeacherAttendancePage />} />
        <Route path="students/:studentId" element={<TeacherStudentPage />} />
        <Route path="courses/:courseId" element={<TeacherCoursePage />} />
      </Route>
      <Route
        path="/admin"
        element={
          <AdminRoute>
            <AdminLayout />
          </AdminRoute>
        }
      >
        <Route index element={<AdminDashboardPage />} />
        <Route path="students" element={<AdminStudentsPage />} />
        <Route path="students/:id" element={<AdminStudentFormPage />} />
        <Route path="teachers" element={<AdminTeachersPage />} />
        <Route path="teachers/:id" element={<AdminTeacherFormPage />} />
        <Route path="courses" element={<AdminCoursesPage />} />
        <Route path="courses/:id" element={<AdminCourseFormPage />} />
        <Route path="groups" element={<AdminGroupsPage />} />
        <Route path="groups/:groupName" element={<AdminGroupFormPage />} />
        <Route path="enrollments" element={<AdminEnrollmentsPage />} />
      </Route>
      <Route path="*" element={<Navigate to={token ? homeForRole(role) : "/login"} replace />} />
    </Routes>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppRoutes />
    </AuthProvider>
  );
}
