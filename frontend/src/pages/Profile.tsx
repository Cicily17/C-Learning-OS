import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { GraduationCap, IdCard, School, Users, BookMarked, CalendarDays, LogOut } from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { authApi, gameApi } from '../api/client'
import { CatAvatar, MascotMark } from '../components/Brand'
import type { User } from '../types'

type Field = { label: string; value: string; icon: typeof School }

export default function Profile() {
  const navigate = useNavigate()
  const [user, setUser] = useState<User | null>(null)
  const [stats, setStats] = useState<any>(null)
  const [err, setErr] = useState('')

  useEffect(() => {
    authApi.me().then((r) => setUser(r.data)).catch((e) => setErr(e.message))
    gameApi.profile().then((r) => setStats(r.data)).catch(() => {})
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
        <button className="theme-toggle" onClick={logout}>
          <LogOut size={14} /> 退出登录
        </button>
      </section>

      {err && <div className="panel p-4 text-sm text-danger">读取账号信息失败：{err}</div>}

      <section className="panel p-6">
        <div className="mb-5 flex items-center gap-2">
          <CatAvatar size={26} />
          <Heading level={3}>注册信息</Heading>
          <span className="ml-auto text-xs text-steel-500">注册时自动保存，登录只需姓名 + 学号 + 密码</span>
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
          { label: '累计练习', value: stats?.stats?.practice_count ?? 0 },
        ].map((s) => (
          <div key={s.label} className="panel p-5">
            <div className="eyebrow mb-2">{s.label}</div>
            <div className="display-num text-neon">{s.value}</div>
          </div>
        ))}
      </section>
    </div>
  )
}
