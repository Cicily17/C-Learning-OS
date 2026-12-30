import axios from 'axios'
import { getShareCode, withShareCode } from '../lib/sharecode'

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('clo_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
    config.headers['X-Auth-Token'] = token
  }
  const sharecode = getShareCode()
  if (sharecode) config.params = { ...config.params, sharecode }
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('clo_token')
      localStorage.removeItem('clo_user')
      if (window.location.pathname !== '/login') window.location.href = withShareCode('/login')
    }
    return Promise.reject(new Error(readError(error)))
  },
)

const FIELD_NAMES: Record<string, string> = {
  school: '学校', major: '专业', class_name: '班级',
  real_name: '姓名', student_id: '学号', password: '密码',
}

/** 把后端错误统一成一句人话：字符串 detail 直接用，Pydantic 校验数组翻译成字段提示。 */
function readError(error: { response?: { status?: number; data?: { detail?: unknown } } }): string {
  const detail = error.response?.data?.detail
  if (typeof detail === 'string' && detail.trim()) return detail
  if (Array.isArray(detail)) {
    const parts = detail.slice(0, 3).map((item) => {
      const loc = Array.isArray((item as { loc?: unknown[] }).loc) ? (item as { loc: unknown[] }).loc : []
      const field = String(loc[loc.length - 1] ?? '')
      const msg = String((item as { msg?: string }).msg || '格式不正确')
      const label = FIELD_NAMES[field] || field
      if (msg.includes('at least') && /password/i.test(field)) return `${label}至少 6 位`
      if (msg.includes('at least')) return `${label}太短了`
      if (msg.includes('missing')) return `请填写${label}`
      return `${label}：${msg}`
    })
    if (parts.length) return parts.join('；')
  }
  if (error.response?.status === 401) return '登录已过期，请重新登录'
  return '请求失败，请稍后重试'
}

export type RegisterPayload = {
  school: string
  major: string
  student_id: string
  real_name: string
  class_name: string
  password: string
}

export type LoginPayload = { real_name: string; student_id: string; password: string }

export const authApi = {
  register: (data: RegisterPayload) => api.post('/auth/register', data),
  login: (data: LoginPayload) => api.post('/auth/login', data),
  me: () => api.get('/auth/me'),
}

export const zsbApi = {
  overview: () => api.get('/zsb/overview'),
  papers: (params?: { year?: string; keyword?: string; region?: string; school?: string }) => api.get('/zsb/papers', { params }),
  paper: (id: string) => api.get(`/zsb/papers/${id}`),
  practicePaper: (id: string) => api.post(`/zsb/papers/${id}/practice`),
  submitOnlinePaper: (id: string, data: { answers: Record<string, string>; duration_seconds?: number }) =>
    api.post(`/zsb/papers/${id}/submit-online`, data),
  questions: (params?: {
    keyword?: string
    difficulty?: string
    region?: string
    school?: string
    topic?: string
    status?: string
    page?: number
    size?: number
  }) => api.get('/zsb/questions', { params }),
  checkin: () => api.get('/zsb/checkin'),
  doCheckin: () => api.post('/zsb/checkin'),
}

export const leaderboardApi = {
  list: (type: 'duration' | 'accuracy' | 'count', limit = 10) =>
    api.get('/leaderboard', { params: { type, limit } }),
}

export const learningApi = {
  chapters: () => api.get('/learning/chapters'),
  kps: (params?: { chapter_id?: string; keyword?: string }) => api.get('/learning/knowledge-points', { params }),
  kp: (id: string) => api.get(`/learning/knowledge-points/${id}`),
  updateProgress: (id: string, data: Record<string, unknown>) => api.put(`/learning/knowledge-points/${id}/progress`, data),
  toggleFavorite: (data: { target_type: string; target_id: string }) => api.post('/learning/favorites', data),
  favorites: () => api.get('/learning/favorites'),
  dashboard: () => api.get('/learning/dashboard'),
  textbookItems: (params?: {
    chapter_id?: string
    kp_id?: string
    kind?: string
    book_chapter?: string
    keyword?: string
    status?: string
  }) => api.get('/learning/textbook/items', { params }),
  startTextbookPractice: (data: {
    question_ids?: string[]
    chapter_id?: string
    kp_id?: string
    kind?: string
    book_chapter?: string
    difficulty?: string
    question_type?: string
    keyword?: string
    count?: number
    shuffle?: boolean
    time_limit_minutes?: number | null
    title?: string
  }) => api.post('/learning/textbook/practice', data),
  startTextbookExam: (data: {
    question_ids?: string[]
    chapter_id?: string
    kp_id?: string
    kind?: string
    book_chapter?: string
    difficulty?: string
    question_type?: string
    keyword?: string
    count?: number
    shuffle?: boolean
    time_limit_minutes?: number | null
    title?: string
  }) => api.post('/learning/textbook/exam', data),
}

export const practiceApi = {
  create: (data: Record<string, unknown>) => api.post('/practice/sessions', data),
  session: (id: string) => api.get(`/practice/sessions/${id}`),
  saveAnswer: (id: string, data: Record<string, unknown>) => api.post(`/practice/sessions/${id}/answers`, data),
  hint: (id: string, questionId: string, level: number) =>
    api.post(`/practice/sessions/${id}/hint`, null, { params: { question_id: questionId, level } }),
  answer: (id: string, questionId: string) =>
    api.get(`/practice/sessions/${id}/answer`, { params: { question_id: questionId } }),
  favorite: (id: string, questionId: string) =>
    api.post(`/practice/sessions/${id}/favorite`, null, { params: { question_id: questionId } }),
  submit: (id: string) => api.post(`/practice/sessions/${id}/submit`),
  result: (id: string) => api.get(`/practice/sessions/${id}/result`),
  history: () => api.get('/practice/history'),
  wrongQuestions: () => api.get('/practice/wrong-questions'),
  deleteHistory: (id: string) => api.delete(`/practice/history/${id}`),
  clearHistory: () => api.delete('/practice/history'),
}

export const examsApi = {
  createPaper: (data: Record<string, unknown>) => api.post('/exams/papers', data),
  papers: () => api.get('/exams/papers'),
  paper: (id: string) => api.get(`/exams/papers/${id}`),
  start: (paperId: string) => api.post('/exams/sessions', null, { params: { paper_id: paperId } }),
  session: (id: string) => api.get(`/exams/sessions/${id}`),
  saveAnswer: (id: string, data: Record<string, unknown>) => api.post(`/exams/sessions/${id}/answers`, data),
  mark: (id: string, data: Record<string, unknown>) => api.post(`/exams/sessions/${id}/mark`, data),
  submit: (id: string) => api.post(`/exams/sessions/${id}/submit`),
  result: (id: string) => api.get(`/exams/sessions/${id}/result`),
  history: () => api.get('/exams/history'),
  deleteHistory: (id: string) => api.delete(`/exams/history/${id}`),
  clearHistory: () => api.delete('/exams/history'),
}

export const questionsApi = {
  availability: (data: Record<string, unknown>) => api.post('/questions/availability', data),
  aiGenerate: (data: Record<string, unknown>) => api.post('/questions/ai-generate', data),
  custom: (data: Record<string, unknown>) => api.post('/questions/custom', data),
  mine: () => api.get('/questions/mine'),
  remove: (id: string) => api.delete(`/questions/${id}`),
}

export const gameApi = {
  map: () => api.get('/game/map'),
  profile: () => api.get('/game/profile'),
  startChallenge: (chapterId: string) => api.post(`/game/chapters/${chapterId}/challenge`),
}

export const aiApi = {
  chat: (data: Record<string, unknown>) => api.post('/ai/chat', data),
  config: () => api.get('/ai/config'),
  run: (data: { code: string; stdin?: string }) => api.post('/ai/run', data),
  codeHint: (data: { question: string; code: string; level: number; question_type: string; difficulty: string }) =>
    api.post('/ai/code-hint', data),
}

export default api
