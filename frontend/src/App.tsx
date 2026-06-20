import { Routes, Route, Navigate } from 'react-router-dom'
import ProtectedRoute from './components/ProtectedRoute'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import DashboardPage from './pages/DashboardPage'
import ProfilePage from './pages/ProfilePage'
import SkillsPage from './pages/SkillsPage'
import SkillGapPage from './pages/SkillGapPage'
import CoursesPage from './pages/CoursesPage'
import CourseDetailPage from './pages/CourseDetailPage'
import MyLearningPage from './pages/MyLearningPage'
import LearnPlayerPage from './pages/LearnPlayerPage'
import QuizPage from './pages/QuizPage'
import AssignmentPage from './pages/AssignmentPage'
import ExternalLearningPage from './pages/ExternalLearningPage'
import CertificationsPage from './pages/CertificationsPage'
import ManagerPage from './pages/ManagerPage'
import AdminPage from './pages/AdminPage'
import InstructorPage from './pages/InstructorPage'
import LeaderboardPage from './pages/LeaderboardPage'
import VerifyPage from './pages/VerifyPage'
import PublicApplyPage from './pages/PublicApplyPage'
import RecruitmentJobsPage from './pages/RecruitmentJobsPage'
import RecruitmentJobDetailPage from './pages/RecruitmentJobDetailPage'

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route path="/verify/:serial" element={<VerifyPage />} />
      <Route path="/apply/:jobId" element={<PublicApplyPage />} />
      <Route element={<ProtectedRoute />}>
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/profile/skills" element={<SkillsPage />} />
        <Route path="/profile/skill-gap" element={<SkillGapPage />} />
        <Route path="/courses" element={<CoursesPage />} />
        <Route path="/courses/:slug" element={<CourseDetailPage />} />
        <Route path="/learn/:slug/:lessonId" element={<LearnPlayerPage />} />
        <Route path="/learn/:slug/:lessonId/quiz" element={<QuizPage />} />
        <Route path="/learn/:slug/:lessonId/assignment" element={<AssignmentPage />} />
        <Route path="/my-learning" element={<MyLearningPage />} />
        <Route path="/my-learning/external" element={<ExternalLearningPage />} />
        <Route path="/my-learning/certifications" element={<CertificationsPage />} />
        <Route path="/manager" element={<ManagerPage />} />
        <Route path="/admin" element={<AdminPage />} />
        <Route path="/instructor" element={<InstructorPage />} />
        <Route path="/leaderboard" element={<LeaderboardPage />} />
        <Route path="/recruitment/jobs" element={<RecruitmentJobsPage />} />
        <Route path="/recruitment/jobs/:jobId" element={<RecruitmentJobDetailPage />} />
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}
