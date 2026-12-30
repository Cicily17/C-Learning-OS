import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { GraduationCap, IdCard, School, Users, BookMarked, CalendarDays, LogOut, Archive, CheckCircle2, Clock } from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { authApi, gameApi, learningApi } from '../api/client'
import { CatAvatar, MascotMark } from '../components/Brand'
import type { User } from '../types'

type Field = { label: string; value: string; icon: typeof School }

export default function Profile() {
  const navigate = useNavigate()
  const [user, setUser] = useState<User | null>(null)
  const [stats, setStats] = useState<any>(null)
  const [dash, setDash] = useState<any>(null)
  const [err, setErr] = useState('')

  useEffect(() => {
    authApi.me().then((r) => setUser(r.data)).catch((e) => setErr(e.message))
    gameApi.profile().then((r) => setStats(r.data)).catch(() => {})
    learningApi.dashboard().then((r) => setDash(r.data)).catch(() => {})
  }, [])

  const logout = () => {
    localStorage.removeItem('clo_token')
    localStorage.removeItem('clo_user')
    navigate('/login', { replace: true })
  }

  const fields: Field[] = [
    { label: '学校', value: user?.school || '—', icon: School },
    { label: '专业', value: user?.major || '—', icon: BookMarked },
    { label: '姓名', value: user?.real_name || '—', icon: Users },
    { label: '学号', value: user?.student_id || user?.username || '—', icon: IdCard },
    { label: '班级', value: user?.class_name || '—', icon: CalendarDays },
    { label: '身份', value: '在校学生', icon: GraduationCap },
  ]

  const recentRecords: any[] = dash?.recent_records || []
  const studyMinutes = Math.round((user?.total_study_seconds ?? dash?.user?.total_study_seconds ?? 0) / 60)

  return (
    <div className="space-y-5">
      <section className="panel zsb-hero flex flex-wrap items-center justify-between gap-4 p-6">
        <div className="flex items-center gap-4">
          <MascotMark size={58} />
          <div>
            <div className="eyebrow mb-1">PERSONAL CENTER · 个人中心</div>
            <Heading level={2}>{user?.real_name || '同学'}的学习档案</Heading>
            <Text type="supporting">{user?.school || '—'} · {user?.major || '—'} · {user?.class_name || '—'}</Text>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Link to="/archive" className="theme-toggle !border-neon/40 !text-neon">
            <Archive size={14} /> 完整学习档案
          </Link>
          <button className="theme-toggle" onClick={logout}>
            <LogOut size={14} /> 退出登录
          </button>
        </div>
      </section>

      {err && <div className="panel p-4 text-sm text-danger">读取账号信息失败：{err}</div>}

      <section className="panel p-6">
        <div className="mb-5 flex items-center gap-2">
          <CatAvatar size={26} />
          <Heading level={3}>注册信息</Heading>
          <span className="ml-auto text-xs text-steel-500">账号、练习与错题均实时同步至后端数据库</span>
        </div>
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {fields.map((f) => {
            const Icon = f.icon
            return (
              <div key={f.label} className="profile-field">
                <div className="profile-label flex items-center gap-1.5"><Icon size={12} /> {f.label}</div>
                <div className="profile-value">{f.value}</div>
              </div>
            )
          })}
        </div>
      </section>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {[
          { label: '当前等级', value: `Lv.${stats?.level?.level ?? user?.level ?? 1}` },
          { label: '累计经验', value: stats?.level?.exp ?? user?.exp ?? 0 },
          { label: '连续学习', value: `${stats?.streak_days ?? user?.streak_days ?? 0} 天` },
          { label: '累计学时', value: `${studyMinutes} 分钟` },
          { label: '累计练习', value: dash?.total_practice ?? stats?.stats?.practice_count ?? 0 },
          { label: '模拟考试', value: dash?.total_exam ?? stats?.stats?.exam_count ?? 0 },
          { label: '平均正确率', value: `${Math.round((dash?.avg_accuracy ?? 0) * 100)}%` },
          { label: '待复习错题', value: dash?.wrong_count ?? 0 },
        ].map((s) => (
          <div key={s.label} className="panel p-5">
            <div className="eyebrow mb-2">{s.label}</div>
            <div className="display-num text-neon">{s.value}</div>
          </div>
        ))}
      </section>

      <section className="panel p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <CheckCircle2 size={18} className="text-neon" />
            <Heading level={3}>最近档案同步记录</Heading>
          </div>
          <Link to="/archive" className="text-xs text-neon hover:underline">查看全部练习 / 考试 / 错题本 →</Link>
        </div>
        {recentRecords.length === 0 ? (
          <Text type="supporting">暂无学习记录，去知识点课堂或专升本专栏完成一次练习后会自动同步到这里。</Text>
        ) : (
          <div className="space-y-2">
            {recentRecords.slice(0, 8).map((rec: any) => {
              const rtype = rec.type || rec.record_type || ''
              const label = rtype === 'practice' ? '练习记录'
                : rtype === 'exam' ? '模拟考试'
                : rtype === 'knowledge' ? '知识点学习'
                : (rtype || '学习记录')
              let detail: Record<string, any> = {}
              if (typeof rec.detail === 'string') {
                try { detail = JSON.parse(rec.detail || '{}') } catch { detail = {} }
              } else if (rec.detail && typeof rec.detail === 'object') {
                detail = rec.detail
              }
              const durSec = rec.duration_seconds ?? detail.duration_seconds ?? 0
              const acc = typeof detail.accuracy === 'number' ? `正确率 ${Math.round(detail.accuracy * 100)}%` : ''
              const title = detail.paper_name || (detail.total ? `${detail.correct ?? 0}/${detail.total} 题` : '') || '已同步'
              const linkTo = rtype === 'practice' && rec.ref_id
                ? `/practice/result/${rec.ref_id}`
                : rtype === 'exam' && rec.ref_id
                ? `/exams/result/${rec.ref_id}`
                : '/archive'
              return (
                <Link
                  key={rec.id}
                  to={linkTo}
                  className="flex flex-wrap items-center justify-between gap-3 rounded-xl border px-4 py-3 transition hover:border-neon/40"
                  style={{ borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)' }}
                >
                  <div className="flex min-w-0 items-center gap-2.5">
                    <span className={rtype === 'exam' ? 'tag-challenge' : 'tag-neon'}>{label}</span>
                    <span className="truncate text-sm text-text-primary">{title}</span>
                    {acc && <span className="tag-muted">{acc}</span>}
                  </div>
                  <div className="flex items-center gap-3 text-xs text-steel-500">
                    {durSec > 0 && (
                      <span className="inline-flex items-center gap-1"><Clock size={12} /> {Math.max(1, Math.round(durSec / 60))} 分钟</span>
                    )}
                    <span>{rec.created_at ? new Date(rec.created_at).toLocaleString('zh-CN') : ''}</span>
                  </div>
                </Link>
              )
            })}
          </div>
        )}
      </section>
    </div>
  )
}
