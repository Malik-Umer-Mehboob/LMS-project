import { request, setToken, getToken, API_URL } from './http'

export interface User {
  id: string
  email: string
  full_name: string
  avatar_url: string
  department: { id: string; name: string; slug: string } | null
  job_title: string
  roles: string[]
  manager_id: string | null
  job_role_id: string | null
  is_active: boolean
  created_at: string
}

export interface Department {
  id: string
  name: string
  slug: string
}

export interface CourseDetail {
  id: string
  title: string
  slug: string
  summary: string
  difficulty?: string
  estimated_minutes?: number
  modules: { id: string; title: string; lessons: { id: string; title: string; content_type: string }[] }[]
}

export interface LessonDetail {
  id: string
  title: string
  content_type: string
  course: { id: string; slug: string; title: string }
  video?: {
    provider: string
    embed_url: string
    thumbnail_url?: string
    supports_progress_tracking: boolean
    duration_seconds: number
  }
  article?: { body_markdown: string }
  quiz_id?: string
  assignment_id?: string
  progress: {
    status: string
    progress_percent: number
    can_mark_complete?: boolean
    gate_message?: string | null
  }
  pending_gating_quizzes?: { lesson_id: string; title: string }[]
  sidebar: { id: string; title: string; status: string; content_type: string }[]
}

export const api = {
  register: (body: { email: string; password: string; full_name: string; department_id?: string }) =>
    request<{ access: string; refresh: string; user: User }>('/api/v1/auth/register', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  login: (email: string, password: string) =>
    request<{ access: string; user: User }>('/api/v1/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    }),

  logout: () => request('/api/v1/auth/logout', { method: 'POST' }),
  me: () => request<User>('/api/v1/auth/me'),
  departments: () => request<Department[]>('/api/v1/auth/departments'),

  uploadAvatar: (file: File) => {
    const form = new FormData()
    form.append('avatar', file)
    return request<{ avatar_url: string; user: User }>('/api/v1/users/me/avatar', { method: 'POST', body: form })
  },

  courses: (q?: string) => request<CourseDetail[]>(`/api/v1/courses${q ? `?q=${encodeURIComponent(q)}` : ''}`),
  course: (slug: string) => request<CourseDetail>(`/api/v1/courses/${slug}`),
  enroll: (courseId: string) => request<{ id: string }>(`/api/v1/courses/${courseId}/enroll`, { method: 'POST' }),

  myEnrollments: () =>
    request<
      {
        id: string
        course: { id: string; title: string; slug: string; cover_image_url: string }
        progress_percent: number
        completed_at: string | null
      }[]
    >('/api/v1/users/me/enrollments'),

  lessonDetail: (lessonId: string) => request<LessonDetail>(`/api/v1/lessons/${lessonId}/detail`),
  lessonProgress: (lessonId: string, body: Record<string, unknown>) =>
    request(`/api/v1/lessons/${lessonId}/progress`, { method: 'POST', body: JSON.stringify(body) }),
  completeLesson: (lessonId: string, method = 'manual') =>
    request(`/api/v1/lessons/${lessonId}/complete`, { method: 'POST', body: JSON.stringify({ completion_method: method }) }),

  setLessonVideo: (lessonId: string, sourceUrl: string) =>
    request<{ provider: string; embed_url: string }>(`/api/v1/lessons/${lessonId}/video`, {
      method: 'POST',
      body: JSON.stringify({ source_url: sourceUrl }),
    }),

  quiz: (lessonId: string) =>
    request<{
      id: string
      title: string
      pass_threshold_percent: number
      questions: { id: string; question_text: string; options: { id: string; option_text: string }[] }[]
    }>(`/api/v1/lessons/${lessonId}/quiz`),
  startQuiz: (quizId: string) =>
    request<{ attempt_id: string }>(`/api/v1/quizzes/${quizId}/attempts/start`, { method: 'POST' }),
  submitQuiz: (attemptId: string, answers: Record<string, string>) =>
    request<{ score_percent: number; passed: boolean }>(`/api/v1/quiz-attempts/${attemptId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ answers }),
    }),

  assignment: (lessonId: string) =>
    request<{ id: string; title: string; instructions_markdown: string; submission_type: string }>(
      `/api/v1/lessons/${lessonId}/assignment`,
    ),
  submitAssignment: (assignmentId: string, data: FormData | Record<string, string>) => {
    if (data instanceof FormData) {
      return request<{ id: string }>(`/api/v1/assignments/${assignmentId}/submissions`, { method: 'POST', body: data })
    }
    return request<{ id: string }>(`/api/v1/assignments/${assignmentId}/submissions`, {
      method: 'POST',
      body: JSON.stringify(data),
    })
  },

  myCertificates: () =>
    request<{ id: string; serial_number: string; course_title: string; issued_at: string }[]>('/api/v1/certificates/me'),
  downloadCertificate: (id: string) => `${API_URL}/api/v1/certificates/${id}/download`,

  externalLearning: () =>
    request<{ id: string; title: string; provider: string; item_type: string; status: string }[]>(
      '/api/v1/users/me/external-learning',
    ),
  createExternalLearning: (body: Record<string, unknown>) =>
    request('/api/v1/users/me/external-learning', { method: 'POST', body: JSON.stringify(body) }),
  externalCerts: () =>
    request<{ id: string; name: string; issuer: string; issued_on: string; status_color: string }[]>(
      '/api/v1/users/me/external-certifications',
    ),
  learningTimeline: (userId: string) =>
    request<{ type: string; title: string; date: string; status: string }[]>(`/api/v1/users/${userId}/learning-timeline`),

  skillGap: (userId: string) =>
    request<{ job_role: { name: string } | null; gaps: { skill: { name: string }; gap: number }[] }>(
      `/api/v1/users/${userId}/skill-gap`,
    ),

  leaderboard: () =>
    request<{ leaderboard: { rank: number; name: string; points: number }[]; my_points: number }>('/api/v1/leaderboard'),
  gamification: () =>
    request<{ total_points: number; badges: { name: string }[]; recent_points: { points: number; reason: string }[] }>(
      '/api/v1/users/me/gamification',
    ),
  notifications: () =>
    request<{ unread_count: number; notifications: { id: string; title: string; body: string; is_read: boolean }[] }>(
      '/api/v1/notifications',
    ),
  markNotificationsRead: () => request('/api/v1/notifications', { method: 'POST' }),

  managerTeam: () =>
    request<
      {
        id: string
        full_name: string
        email: string
        progress_percent: number
        last_completed_at: string | null
      }[]
    >('/api/v1/manager/team'),
  managerOverview: () => request<{ team_size: number; avg_completion: number }>('/api/v1/manager/team/overview'),
  managerCompletions: () =>
    request<
      {
        user_name: string
        course_title: string
        completed_at: string
        progress_percent: number
      }[]
    >('/api/v1/manager/team/completions'),
  managerAssign: (courseId: string, userIds: string[], dueDate?: string) =>
    request<{ created: string[]; assigned_count: number; skipped: string[] }>('/api/v1/manager/assignments', {
      method: 'POST',
      body: JSON.stringify({ course_id: courseId, user_ids: userIds, due_date: dueDate }),
    }),
  managerNudge: (userId: string, message: string) =>
    request('/api/v1/manager/nudges', { method: 'POST', body: JSON.stringify({ user_id: userId, message }) }),
  managerHeatmap: () =>
    request<{ users: { name: string }[]; skills: string[]; matrix: number[][] }>('/api/v1/manager/reports/skill-gap-heatmap'),
  managerCourseHeatmap: () =>
    request<{
      users: { id: string; name: string }[]
      courses: { id: string; title: string }[]
      matrix: number[][]
    }>('/api/v1/manager/reports/course-progress-heatmap'),

  courseWorkspace: (courseId: string) =>
    request<{ notes: string; todos: { id: string; text: string; is_done: boolean }[] }>(
      `/api/v1/courses/${courseId}/workspace`,
    ),
  updateCourseWorkspace: (courseId: string, notes: string) =>
    request<{ notes: string; todos: { id: string; text: string; is_done: boolean }[] }>(
      `/api/v1/courses/${courseId}/workspace`,
      { method: 'PATCH', body: JSON.stringify({ notes }) },
    ),
  addCourseTodo: (courseId: string, text: string) =>
    request(`/api/v1/courses/${courseId}/todos`, { method: 'POST', body: JSON.stringify({ text }) }),
  updateCourseTodo: (courseId: string, todoId: string, body: { text?: string; is_done?: boolean }) =>
    request(`/api/v1/courses/${courseId}/todos/${todoId}`, { method: 'PATCH', body: JSON.stringify(body) }),
  deleteCourseTodo: (courseId: string, todoId: string) =>
    request(`/api/v1/courses/${courseId}/todos/${todoId}`, { method: 'DELETE' }),

  instructorSubmissions: () =>
    request<
      {
        id: string
        learner: string
        course: string
        assignment: string
        submitted_at: string | null
        content_text: string
        url: string
        file_url: string
      }[]
    >('/api/v1/instructor/submissions'),
  gradeSubmission: (id: string, score: number, feedback: string) =>
    request(`/api/v1/submissions/${id}/grade`, {
      method: 'POST',
      body: JSON.stringify({ score, feedback_markdown: feedback }),
    }),

  adminOverview: () => request<Record<string, number>>('/api/v1/admin/analytics/overview'),
  auditLogs: () => request<{ action: string; user: string; created_at: string }[]>('/api/v1/admin/audit-logs'),

  verify: (serial: string) =>
    request<{ holder_name: string; course_title: string; is_valid: boolean }>(`/api/v1/verify/${serial}`),

  // ── Recruitment (protected) ──────────────────────────────────────────────
  recruitmentJobs: () =>
    request<{
      id: string; title: string; department: string; description: string;
      deadline: string | null; is_active: boolean; posted_by: string | null; created_at: string;
    }[]>('/api/v1/recruitment/jobs/'),

  recruitmentJob: (id: string) =>
    request<{
      id: string; title: string; department: string; description: string;
      deadline: string | null; is_active: boolean; posted_by: string | null; created_at: string;
    }>(`/api/v1/recruitment/jobs/${id}/`),

  recruitmentCreateJob: (body: { title: string; department: string; description: string; deadline?: string }) =>
    request<{ id: string }>('/api/v1/recruitment/jobs/', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  recruitmentUpdateJob: (id: string, body: Record<string, unknown>) =>
    request(`/api/v1/recruitment/jobs/${id}/`, {
      method: 'PATCH',
      body: JSON.stringify(body),
    }),

  recruitmentApplicants: (jobId: string) =>
    request<{
      id: string; name: string; email: string; phone: string;
      applied_at: string; resume_file: string;
    }[]>(`/api/v1/recruitment/jobs/${jobId}/applicants/`),

  recruitmentSuggestions: (jobId: string) =>
    request<{
      id: string; name: string; email: string;
      previous_job_title: string; rating: number;
    }[]>(`/api/v1/recruitment/jobs/${jobId}/suggestions/`),

  recruitmentReview: (applicantId: string, body: { rating: number; notes: string; status: string }) =>
    request<{ id: string; rating: number; notes: string; status: string; created_at: string }>(
      `/api/v1/recruitment/applicants/${applicantId}/review/`,
      { method: 'POST', body: JSON.stringify(body) },
    ),

  recruitmentRejectEmail: (applicantId: string) =>
    request<{ message: string }>(
      `/api/v1/recruitment/applicants/${applicantId}/reject-email/`,
      { method: 'POST' },
    ),

  setToken,
  getToken,
}

export { API_URL }
