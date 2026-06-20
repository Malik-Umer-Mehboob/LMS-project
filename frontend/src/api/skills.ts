import { request } from './http'

export interface GapItem {
  skill: { id: string; name: string; slug: string; category: string }
  required_level: number
  current_level: number
  gap: number
}

export const skillsApi = {
  list: () => request<{ id: string; name: string; slug: string; category: { name: string } }[]>('/api/v1/skills'),
  mySkills: () => request<{ id: string; skill: { id: string; name: string }; self_rated_level: number }[]>('/api/v1/users/me/skills'),
  rate: (skillId: string, level: number) =>
    request(`/api/v1/users/me/skills/${skillId}`, { method: 'PUT', body: JSON.stringify({ self_rated_level: level }) }),
  skillGap: (userId: string, jobRoleId?: string) => {
    const q = jobRoleId ? `?job_role_id=${jobRoleId}` : ''
    return request<{ job_role: { name: string } | null; gaps: GapItem[] }>(`/api/v1/users/${userId}/skill-gap${q}`)
  },
  jobRoles: () => request<{ id: string; name: string; slug: string }[]>('/api/v1/job-roles'),
}
