import { useEffect, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'
import { ShieldCheck, BookOpen, Dumbbell, GraduationCap } from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { TextInput } from '@astryxdesign/core/TextInput'
import { Button } from '@astryxdesign/core/Button'
import { authApi, type RegisterPayload, type LoginPayload } from '../api/client'
import { BrandLockup, MascotSticker } from '../components/Brand'
import { useToast } from '../components/Layout'

const DRAFT_KEY = 'clo_register_draft'
const LOGIN_KEY = 'clo_login_draft'

const emptyRegister: RegisterPayload = {
  school: '', major: '', student_id: '', real_name: '', class_name: '', password: '',
}
const emptyLogin: LoginPayload = { real_name: '', student_id: '', password: '' }

function load<T>(key: string, fallback: T): T {
  try {
    const raw = localStorage.getItem(key)
    return raw ? { ...fallback, ...JSON.parse(raw) } : fallback
  } catch {
    return fallback
  }
}

export default function Login() {
  const navigate = useNavigate()
  const toast = useToast()
  const [mode, setMode] = useState<'login' | 'register'>('login')
  const [reg, setReg] = useState<RegisterPayload>(() => load(DRAFT_KEY, emptyRegister))
  const [login, setLogin] = useState<LoginPayload>(() => load(LOGIN_KEY, emptyLogin))
  const [busy, setBusy] = useState(false)

  // 注册内容自动保存：刷新/关页后仍在，注册成功后转成正式账号信息
  useEffect(() => { localStorage.setItem(DRAFT_KEY, JSON.stringify(reg)) }, [reg])
  useEffect(() => { localStorage.setItem(LOGIN_KEY, JSON.stringify(login)) }, [login])

  if (localStorage.getItem('clo_token')) return <Navigate to="/" replace />

  const setR = (k: keyof RegisterPayload) => (v: string) => setReg((p) => ({ ...p, [k]: v }))
  const setL = (k: keyof LoginPayload) => (v: string) => setLogin((p) => ({ ...p, [k]: v }))

  const trim = (v: string) => v.replace(/\u3000/g, ' ').trim()

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (mode === 'register') {
      setReg((p) => ({ ...p, school: trim(p.school), major: trim(p.major), class_name: trim(p.class_name), real_name: trim(p.real_name), student_id: trim(p.student_id) }))
    } else {
      setLogin((p) => ({ ...p, real_name: trim(p.real_name), student_id: trim(p.student_id) }))
    }
    const data = mode === 'login'
      ? { real_name: trim(login.real_name), student_id: trim(login.student_id), password: login.password.trim() }
      : { ...reg, school: trim(reg.school), major: trim(reg.major), class_name: trim(reg.class_name), real_name: trim(reg.real_name), student_id: trim(reg.student_id), password: reg.password.trim() }
    const missing = mode === 'login'
      ? [!login.real_name && '姓名', !login.student_id && '学号', !login.password && '密码']
      : [!reg.school && '学校', !reg.major && '专业', !reg.student_id && '学号',
         !reg.real_name && '姓名', !reg.class_name && '班级', !reg.password && '密码']
    const empty = missing.filter(Boolean)
    if (empty.length) {
      toast(`请填写：${empty.join('、')}`, 'error')
      return
    }
    setBusy(true)
    try {
      const res = mode === 'login'
        ? await authApi.login(data as LoginPayload)
        : await authApi.register(data as RegisterPayload)
      localStorage.setItem('clo_token', res.data.access_token)
      localStorage.setItem('clo_user', JSON.stringify(res.data.user))
      // 注册成功后把账号写进登录草稿：退出再登录时姓名/学号已填好，只需输密码
      localStorage.setItem(LOGIN_KEY, JSON.stringify({
        real_name: res.data.user.real_name || '',
        student_id: res.data.user.student_id || res.data.user.username || '',
        password: '',
      }))
      toast(`欢迎回来，${res.data.user.real_name || res.data.user.username}`, 'success')
      navigate('/', { replace: true })
    } catch (err) {
      const msg = (err as Error).message
      toast(msg, 'error')
      // 学号已存在时自动切到登录页并填好姓名/学号，避免“注册完却登不上”的困惑
      if (mode === 'register' && msg.includes('已注册')) {
        setLogin({ real_name: trim(reg.real_name), student_id: trim(reg.student_id), password: '' })
        setMode('login')
      }
    } finally {
      setBusy(false)
    }
  }

  const fillDemo = () => {
    setMode('login')
    setLogin({ real_name: '演示同学', student_id: '2024000001', password: 'demo1234' })
    toast('已填入演示账号，点击「进入工作台」即可', 'success')
  }

  return (
    <div className="flex min-h-screen items-center justify-center p-6">
      <div className="grid w-full max-w-4xl overflow-hidden rounded-2xl border border-ink-700/70 bg-ink-850/85 shadow-panel backdrop-blur-xl md:grid-cols-2">
        <div className="relative hidden flex-col justify-between overflow-hidden border-r border-ink-700/60 p-9 md:flex">
          <div className="absolute inset-0 opacity-50" style={{
            backgroundImage: 'linear-gradient(rgb(var(--c-neon) / 0.06) 1px,transparent 1px),linear-gradient(90deg,rgb(var(--c-neon) / 0.06) 1px,transparent 1px)',
            backgroundSize: '28px 28px',
          }} />
          <div className="pointer-events-none absolute -left-20 -top-20 h-64 w-64 rounded-full bg-learn/15 blur-3xl" />
          <div className="pointer-events-none absolute -bottom-24 -right-16 h-72 w-72 rounded-full bg-ai/15 blur-3xl" />
          <div className="relative">
            <div className="mb-6"><BrandLockup /></div>
            <div className="mb-3"><Heading level={1} type="display-2">把 C 语言<br />变成一张可探索的地图</Heading></div>
            <Text>知识学习、专项刷题、模拟考试与学习档案，形成完整的训练闭环。所有进度真实保存。</Text>
          </div>
          <div className="relative space-y-4">
            <div className="flex items-center gap-3">
              <BookOpen size={16} className="text-learn" /> <Text type="supporting">75 个知识点 · 12 个章节</Text>
            </div>
            <div className="flex items-center gap-3">
              <GraduationCap size={16} className="text-challenge" /> <Text type="supporting">专升本专栏 · 历年真题卷</Text>
            </div>
            <div className="flex items-center gap-3">
              <Dumbbell size={16} className="text-progress" /> <Text type="supporting">联网排行榜 · 真实学习数据</Text>
            </div>
            <div className="flex items-center gap-3">
              <ShieldCheck size={16} className="text-neon" /> <Text type="supporting">校园账号体系 · bcrypt + JWT</Text>
            </div>
          </div>
          <div className="pointer-events-none absolute bottom-2 right-1 hidden lg:block">
            <MascotSticker size={122} />
          </div>
        </div>

        <div className="p-8 sm:p-10">
          <div className="mb-7 flex gap-4 border-b border-ink-700/60">
            {(['login', 'register'] as const).map((m) => (
              <Button
                key={m}
                label={m === 'login' ? '登录' : '注册新账号'}
                variant={mode === m ? 'primary' : 'ghost'}
                size="sm"
                onClick={() => setMode(m)}
              />
            ))}
          </div>
          <form onSubmit={submit} className="space-y-3">
            {mode === 'register' ? (
              <>
                <TextInput label="学校" value={reg.school} onChange={setR('school')}
                  placeholder="如：某某学院" isRequired width="100%" />
                <div className="grid grid-cols-2 gap-3">
                  <TextInput label="专业" value={reg.major} onChange={setR('major')}
                    placeholder="如：计算机科学与技术" isRequired width="100%" />
                  <TextInput label="班级" value={reg.class_name} onChange={setR('class_name')}
                    placeholder="如：计科 2401 班" isRequired width="100%" />
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <TextInput label="姓名" value={reg.real_name} onChange={setR('real_name')}
                    placeholder="真实姓名" isRequired width="100%" />
                  <TextInput label="学号" value={reg.student_id} onChange={setR('student_id')}
                    placeholder="用于登录" isRequired width="100%" />
                </div>
                <TextInput label="密码" value={reg.password} onChange={setR('password')}
                  type="password" placeholder="至少 6 位" isRequired width="100%" />
                <Text type="supporting">注册信息会自动保存在本机，下次打开继续填写；账号安全保存在服务器。</Text>
              </>
            ) : (
              <>
                <TextInput label="姓名" value={login.real_name} onChange={setL('real_name')}
                  placeholder="注册时填写的姓名" isRequired width="100%" autoComplete="name" />
                <TextInput label="学号" value={login.student_id} onChange={setL('student_id')}
                  placeholder="注册时填写的学号" isRequired width="100%" />
                <TextInput label="密码" value={login.password} onChange={setL('password')}
                  type="password" placeholder="至少 6 位" isRequired width="100%" autoComplete="current-password" />
                <button type="button" onClick={fillDemo}
                  className="w-full rounded-lg border border-dashed border-ink-600/70 px-3 py-2 text-xs text-steel-400 transition hover:border-neon/60 hover:text-neon">
                  演示账号：演示同学 / 2024000001 / demo1234（点击填入）
                </button>
              </>
            )}
            <div className="pt-2">
              <Button type="submit" variant="primary" width="100%"
                label={busy ? '处理中...' : mode === 'login' ? '进入工作台' : '创建账号并进入'}
                isLoading={busy} />
            </div>
          </form>
          <div className="mt-6 text-center">
            <Text type="supporting">密码使用 bcrypt 加盐哈希，会话使用 JWT；学号为唯一账号</Text>
          </div>
        </div>
      </div>
    </div>
  )
}
