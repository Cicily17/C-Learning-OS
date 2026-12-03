import { useCallback, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  GraduationCap, CalendarCheck2, Flame, FileText, Search, Play,
  ClipboardCheck, ChevronLeft, ChevronRight, X, BookOpenCheck, MapPin,
} from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { Button } from '@astryxdesign/core/Button'
import { examsApi, practiceApi, zsbApi } from '../api/client'
import { useToast } from '../components/Layout'
import { MascotMark } from '../components/Brand'

type Paper = {
  id: string; name: string; year: string; region: string; school: string
  kind: string; note: string; question_count: number
  total_score: number; duration_minutes: number; attempts: number; tags: string[]
}
type Q = {
  id: string; question_id: string; question_type: string; difficulty: string
  question_content: string; code_content: string; options_json: string
  tags: string[]; correct_answer: string; explanation: string; paper_score?: number
}

const TABS = [
  { key: 'beijing', label: '北京考区', icon: MapPin },
  { key: 'papers', label: '历年试卷', icon: FileText },
  { key: 'questions', label: '习题翻找', icon: Search },
  { key: 'training', label: '专项练习 / 考试', icon: BookOpenCheck },
] as const

// 北京专升本 C 语言由考点校自主命题；以下为 2025-2026 年公开考纲对应院校
const BJ_SCHOOLS = [
  { name: '北京联合大学', subject: '程序设计基础', chapters: ['概述与算法', '数据类型', '顺序结构', '选择结构', '循环结构', '数组与字符串', '函数', '指针', '结构体与链表', '位运算', '文件'], hint: '范围最宽，含单向链表、位运算与文件定位' },
  { name: '北京石油化工学院', subject: '计算机程序设计基础', chapters: ['C语言概述', '数据类型', '简单程序设计', '选择结构', '循环结构', '数组', '函数', '指针', '结构体', '文件'], hint: '90 分钟 / 100 分：单选 20、读程序 40、改错 10、编程 30' },
  { name: '北方工业大学', subject: 'C语言程序设计', chapters: ['基本结构', '类型与输入输出', '基本语句', '选择', '循环', '数组', '函数', '指针', '结构体', '文件'], hint: '官方对标全国计算机等级考试二级 C 语言' },
]

function optionsOf(raw: string): string[] {
  try {
    const v = JSON.parse(raw || '[]')
    if (Array.isArray(v)) return v.map((o: any) => typeof o === 'string' ? o : `${o.key || o.option_key}. ${o.content || o.option_content || ''}`)
  } catch { /* ignore */ }
  return []
}

export default function Zsb() {
  const navigate = useNavigate()
  const toast = useToast()
  const [tab, setTab] = useState<(typeof TABS)[number]['key']>('beijing')
  const [overview, setOverview] = useState<any>(null)
  const [checkin, setCheckin] = useState<any>(null)
  const [papers, setPapers] = useState<Paper[]>([])
  const [years, setYears] = useState<string[]>([])
  const [year, setYear] = useState('')
  const [keyword, setKeyword] = useState('')
  const [qs, setQs] = useState<Q[]>([])
  const [qTotal, setQTotal] = useState(0)
  const [qPage, setQPage] = useState(1)
  const [qKeyword, setQKeyword] = useState('')
  const [qDifficulty, setQDifficulty] = useState('')
  const [bjSchool, setBjSchool] = useState('')
  const [bjTopic, setBjTopic] = useState('')
  const [bjPapers, setBjPapers] = useState<Paper[]>([])
  const [bjQs, setBjQs] = useState<Q[]>([])
  const [bjTotal, setBjTotal] = useState(0)
  const [bjPage, setBjPage] = useState(1)
  const [openPaper, setOpenPaper] = useState<{ paper: any; questions: Q[] } | null>(null)
  const [busy, setBusy] = useState(false)
  const [count, setCount] = useState(10)
  const [minutes, setMinutes] = useState(15)
  const [examMinutes, setExamMinutes] = useState(60)

  const loadOverview = useCallback(() => {
    zsbApi.overview().then((r) => setOverview(r.data)).catch(() => {})
    zsbApi.checkin().then((r) => setCheckin(r.data)).catch(() => {})
  }, [])

  useEffect(() => { loadOverview() }, [loadOverview])

  useEffect(() => {
    zsbApi.papers({ year: year || undefined, keyword: keyword || undefined })
      .then((r) => { setPapers(r.data.items); setYears(r.data.years) })
      .catch((e) => toast(e.message, 'error'))
  }, [year, keyword, toast])

  useEffect(() => {
    if (tab !== 'questions') return
    zsbApi.questions({ keyword: qKeyword || undefined, difficulty: qDifficulty || undefined, page: qPage, size: 12 })
      .then((r) => { setQs(r.data.items); setQTotal(r.data.total) })
      .catch((e) => toast(e.message, 'error'))
  }, [tab, qKeyword, qDifficulty, qPage, toast])

  useEffect(() => {
    if (tab !== 'beijing') return
    zsbApi.papers({ region: '北京', school: bjSchool || undefined })
      .then((r) => setBjPapers(r.data.items))
      .catch((e) => toast(e.message, 'error'))
  }, [tab, bjSchool, toast])

  useEffect(() => {
    if (tab !== 'beijing') return
    zsbApi.questions({ region: '北京', school: bjSchool || undefined,
      topic: bjTopic || undefined, page: bjPage, size: 12 })
      .then((r) => { setBjQs(r.data.items); setBjTotal(r.data.total) })
      .catch((e) => toast(e.message, 'error'))
  }, [tab, bjSchool, bjTopic, bjPage, qKeyword, qDifficulty, toast])

  const doCheckin = async () => {
    try {
      const r = await zsbApi.doCheckin()
      setCheckin((c: any) => ({ ...c, ...r.data }))
      toast(`打卡成功！连续 ${r.data.streak} 天，+${r.data.exp_gained} 经验`, 'success')
      loadOverview()
    } catch (e) { toast((e as Error).message, 'error') }
  }

  const showPaper = async (p: Paper) => {
    try {
      const r = await zsbApi.paper(p.id)
      setOpenPaper(r.data)
    } catch (e) { toast((e as Error).message, 'error') }
  }

  const practicePaper = async (p: Paper) => {
    try {
      const r = await zsbApi.practicePaper(p.id)
      navigate(`/practice/session/${r.data.session_id}`)
    } catch (e) { toast((e as Error).message, 'error') }
  }

  const startTraining = async () => {
    setBusy(true)
    try {
      const r = await practiceApi.create({
        bank: '专升本', count, difficulties: ['入门', '简单'],
        chapter_ids: [], knowledge_point_ids: [], question_types: [],
        time_limit_minutes: minutes,
      })
      navigate(`/practice/session/${r.data.session_id}`)
    } catch (e) { toast((e as Error).message, 'error') }
    finally { setBusy(false) }
  }

  const startExam = async () => {
    setBusy(true)
    try {
      const paper = await examsApi.createPaper({
        name: `专升本专项模拟卷 · ${new Date().toLocaleDateString('zh-CN')}`,
        bank: '专升本', count, difficulties: ['入门', '简单'],
        chapter_ids: [], knowledge_point_ids: [], question_types: [],
        duration_minutes: examMinutes, type_counts: {}, type_scores: {},
      })
      const r = await examsApi.start(paper.data.id)
      navigate(`/exams/session/${r.data.session_id}`)
    } catch (e) { toast((e as Error).message, 'error') }
    finally { setBusy(false) }
  }

  const startBjTraining = async () => {
    setBusy(true)
    try {
      const r = await practiceApi.create({
        bank: '专升本', region: '北京', school: bjSchool || undefined,
        count, difficulties: ['入门', '简单'],
        chapter_ids: [], knowledge_point_ids: [], question_types: [],
        time_limit_minutes: minutes,
      })
      navigate(`/practice/session/${r.data.session_id}`)
    } catch (e) { toast((e as Error).message, 'error') }
    finally { setBusy(false) }
  }

  const startBjExam = async () => {
    setBusy(true)
    try {
      const paper = await examsApi.createPaper({
        name: `北京专升本${bjSchool || '综合'}专项模拟卷 · ${new Date().toLocaleDateString('zh-CN')}`,
        bank: '专升本', region: '北京', school: bjSchool || undefined,
        count, difficulties: ['入门', '简单'],
        chapter_ids: [], knowledge_point_ids: [], question_types: [],
        duration_minutes: examMinutes, type_counts: {}, type_scores: {},
      })
      const r = await examsApi.start(paper.data.id)
      navigate(`/exams/session/${r.data.session_id}`)
    } catch (e) { toast((e as Error).message, 'error') }
    finally { setBusy(false) }
  }

  const checked = overview?.checked_today || checkin?.checked_today
  const streak = overview?.streak || checkin?.streak || 0
  const history: string[] = checkin?.history || overview?.last_checkins || []

  return (
    <div className="space-y-5">
      <section className="panel zsb-hero flex flex-wrap items-center justify-between gap-5 p-6">
        <div className="flex items-start gap-4">
          <MascotMark size={58} />
          <div>
            <div className="eyebrow mb-2">SPECIAL COLUMN · 专升本专栏</div>
            <Heading level={2}>专升本 · C 语言冲刺专区</Heading>
            <Text type="supporting">北京考区按三校公开考纲编排，其他省份保留历年卷；题目覆盖概念、程序阅读与编程，均可直接开练。</Text>
          </div>
        </div>
        <div className="flex gap-5">
          <div><div className="eyebrow mb-1">基础题</div><div className="display-num text-neon">{overview?.question_count ?? '—'}</div></div>
          <div><div className="eyebrow mb-1">真题卷</div><div className="display-num text-learn">{overview?.paper_count ?? '—'}</div></div>
          <div><div className="eyebrow mb-1">连续打卡</div><div className="display-num text-challenge">{streak}<span className="ml-1 text-sm">天</span></div></div>
        </div>
      </section>

      <section className="panel flex flex-wrap items-center gap-5 p-5">
        <div className="flex items-center gap-3">
          <div className="rounded-xl border border-challenge/30 bg-challenge/10 p-2.5 text-challenge"><Flame size={22} /></div>
          <div>
            <div className="text-sm font-semibold text-text-primary">每日任务打卡</div>
            <Text type="supporting">每天一次，连续打卡记录在当前账号下，自动 +10 经验</Text>
          </div>
        </div>
        <Button label={checked ? '今日已打卡 ✓' : '立即打卡'} variant={checked ? 'ghost' : 'primary'}
          size="sm" isDisabled={!!checked} onClick={doCheckin} />
        <div className="ml-auto flex flex-wrap gap-1.5">
          {Array.from({ length: 14 }, (_, i) => {
            const d = new Date()
            d.setDate(d.getDate() - (13 - i))
            const key = d.toISOString().slice(0, 10)
            return <div key={key} className="checkin-day" data-on={history.includes(key)}>{d.getDate()}</div>
          })}
        </div>
      </section>

      <div className="flex flex-wrap gap-2">
        {TABS.map((t) => {
          const Icon = t.icon
          return (
            <button key={t.key}
              className={`inline-flex items-center gap-2 whitespace-nowrap rounded-xl border px-4 py-2 text-sm transition ${
                tab === t.key ? 'border-neon/50 bg-neon/10 text-neon' : 'border-ink-700/70 bg-ink-900/50 text-steel-400 hover:text-text-primary'
              }`}
              onClick={() => setTab(t.key)}>
              <Icon size={16} /> {t.label}
            </button>
          )
        })}
      </div>

      {tab === 'beijing' && (
        <div className="space-y-5">
          <section className="panel p-5">
            <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
              <div>
                <div className="eyebrow mb-2">BEIJING · 北京考区（优先）</div>
                <Heading level={3}>按目标院校考纲刷题</Heading>
                <Text type="supporting">北京专升本专业课由考点校自主命题，没有全市统一 C 语言真题。本区依据各校公开考纲与官方参考样题编制，卷面明确标注「考纲模拟卷」，不冒充真题。</Text>
              </div>
              <div className="flex gap-5 text-center">
                <div><div className="eyebrow mb-1">北京题</div><div className="display-num text-neon">{overview?.bj_question_count ?? bjTotal}</div></div>
                <div><div className="eyebrow mb-1">北京卷</div><div className="display-num text-learn">{overview?.bj_paper_count ?? bjPapers.length}</div></div>
              </div>
            </div>
            <div className="grid gap-3 md:grid-cols-3">
              {BJ_SCHOOLS.map((s) => {
                const active = bjSchool === s.name
                return (
                  <button key={s.name} onClick={() => { setBjSchool(active ? '' : s.name); setBjPage(1) }}
                    className={`rounded-xl border p-4 text-left transition ${active ? 'border-neon/60 bg-neon/10' : 'hover:border-neon/30'}`}
                    style={active ? undefined : { borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.25)' }}>
                    <div className="mb-1 flex items-center gap-2 text-sm font-semibold text-text-primary">
                      <MapPin size={15} className="text-neon" /> {s.name}
                    </div>
                    <Text type="supporting">{s.subject}</Text>
                    <div className="mt-2 text-xs text-steel-400">{s.hint}</div>
                    <div className="mt-3 flex flex-wrap gap-1">
                      {s.chapters.slice(0, 4).map((c) => <span key={c} className="tag-muted">{c}</span>)}
                      <span className="tag-muted">+{s.chapters.length - 4} 章</span>
                    </div>
                  </button>
                )
              })}
            </div>
            <div className="mt-4 flex flex-wrap items-center gap-2">
              <span className="text-sm text-steel-400">考纲章节</span>
              <button className={`theme-toggle ${!bjTopic ? '!border-neon/60 !text-neon' : ''}`} onClick={() => { setBjTopic(''); setBjPage(1) }}>全部章节</button>
              {(BJ_SCHOOLS.find((s) => s.name === bjSchool)?.chapters || BJ_SCHOOLS[0].chapters).map((c) => (
                <button key={c} className={`theme-toggle ${bjTopic === c ? '!border-neon/60 !text-neon' : ''}`}
                  onClick={() => { setBjTopic(bjTopic === c ? '' : c); setBjPage(1) }}>{c}</button>
              ))}
            </div>
            <div className="mt-4 flex flex-wrap gap-2">
              <Button label={busy ? '组卷中…' : '北京专项练习'} variant="primary" size="sm" onClick={startBjTraining} isLoading={busy} />
              <Button label={busy ? '组卷中…' : '北京专项考试'} variant="ghost" size="sm" onClick={startBjExam} isLoading={busy} />
            </div>
          </section>

          <section className="panel p-5">
            <div className="mb-4 flex items-center justify-between">
              <Heading level={3}>{bjSchool ? `${bjSchool} · 考纲模拟卷` : '北京三校 · 考纲模拟卷'}</Heading>
              <Text type="supporting">共 {bjPapers.length} 套 · 依据公开考纲编制</Text>
            </div>
            <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
              {bjPapers.map((p) => (
                <div key={p.id} className="rounded-xl border p-4" style={{ borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.26)' }}>
                  <div className="mb-2 flex flex-wrap items-center gap-2">
                    <span className="tag-challenge">{p.year} · 北京</span>
                    <span className="tag-muted">{p.kind || '考纲模拟卷'}</span>
                  </div>
                  <div className="mb-2 text-sm font-semibold text-text-primary">{p.name}</div>
                  {p.note && <div className="mb-2 text-xs text-steel-400">{p.note}</div>}
                  <Text type="supporting">{p.question_count} 题 · {p.total_score} 分 · {p.duration_minutes} 分钟</Text>
                  <div className="mt-4 flex gap-2">
                    <Button label="查看试题" variant="ghost" size="sm" onClick={() => showPaper(p)} />
                    <Button label="开始练习" variant="primary" size="sm" onClick={() => practicePaper(p)} />
                  </div>
                </div>
              ))}
              {bjPapers.length === 0 && <Text type="supporting">正在生成北京模拟卷，稍后刷新即可看到。</Text>}
            </div>
          </section>

          <section className="panel p-5">
            <div className="mb-4 flex flex-wrap items-center gap-3">
              <Heading level={3}>北京专升本题库（{bjTotal} 道）</Heading>
              <input value={qKeyword} onChange={(e) => { setQKeyword(e.target.value); setBjPage(1) }}
                placeholder="搜索题干" className="field ml-auto w-auto py-1.5" />
              <select value={qDifficulty} onChange={(e) => { setQDifficulty(e.target.value); setBjPage(1) }}
                className="field w-auto py-1.5">
                <option value="">全部难度</option><option value="入门">入门</option><option value="简单">简单</option>
              </select>
            </div>
            <div className="space-y-2">
              {bjQs.map((q, i) => (
                <details key={q.id} className="rounded-xl border p-4" style={{ borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)' }}>
                  <summary className="cursor-pointer list-none text-sm text-text-primary">
                    <span className="mr-2 font-mono text-xs text-neon">{String((bjPage - 1) * 12 + i + 1).padStart(2, '0')}</span>
                    <span className="tag-muted mr-2">{q.question_type}</span>
                    {q.question_content.slice(0, 90)}{q.question_content.length > 90 ? '…' : ''}
                  </summary>
                  <div className="mt-3 space-y-2 border-t pt-3" style={{ borderColor: 'var(--panel-line)' }}>
                    <div className="whitespace-pre-wrap text-sm text-text-primary">{q.question_content}</div>
                    {q.code_content && <pre className="code-block text-sm">{q.code_content}</pre>}
                    {optionsOf(q.options_json).length > 0 && (
                      <div className="space-y-1 text-sm text-steel-300">
                        {optionsOf(q.options_json).map((o, idx) => <div key={idx}>{o}</div>)}
                      </div>
                    )}
                    <div className="flex flex-wrap gap-1">{(q.tags || []).map((t) => <span key={t} className="tag-muted">{t}</span>)}</div>
                    <div className="text-sm text-neon">答案：{q.correct_answer}</div>
                    {q.explanation && <div className="text-sm text-steel-400">解析：{q.explanation}</div>}
                  </div>
                </details>
              ))}
            </div>
            <div className="mt-4 flex items-center justify-center gap-3">
              <button className="theme-toggle" disabled={bjPage <= 1} onClick={() => setBjPage((p) => p - 1)}><ChevronLeft size={14} /> 上一页</button>
              <span className="text-xs text-steel-500">第 {bjPage} / {Math.max(1, Math.ceil(bjTotal / 12))} 页</span>
              <button className="theme-toggle" disabled={bjPage * 12 >= bjTotal} onClick={() => setBjPage((p) => p + 1)}>下一页 <ChevronRight size={14} /></button>
            </div>
          </section>
        </div>
      )}

      {tab === 'papers' && (
        <section className="panel p-5">
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <Heading level={3}>历年专升本真题卷</Heading>
            <select value={year} onChange={(e) => setYear(e.target.value)}
              className="field ml-auto w-auto py-1.5 text-sm">
              <option value="">全部年份</option>
              {years.map((y) => <option key={y} value={y}>{y} 年</option>)}
            </select>
            <input value={keyword} onChange={(e) => setKeyword(e.target.value)}
              placeholder="搜索省份 / 年份" className="field w-auto py-1.5 text-sm" />
          </div>
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {papers.map((p) => (
              <div key={p.id} className="rounded-xl border p-4" style={{
                borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.28)',
              }}>
                <div className="mb-2 flex items-center gap-2">
                  <span className="tag-challenge">{p.year} · {p.region}</span>
                  {p.attempts > 0 && <span className="tag-muted">已做 {p.attempts} 次</span>}
                </div>
                <div className="mb-2 text-sm font-semibold text-text-primary">{p.name}</div>
                <Text type="supporting">{p.question_count} 题 · {p.total_score} 分 · {p.duration_minutes} 分钟 · 基础难度</Text>
                {p.note && <div className="mt-2 text-xs text-steel-400">{p.note}</div>}
                <div className="mt-4 flex gap-2">
                  <Button label="查看试题" variant="ghost" size="sm" onClick={() => showPaper(p)} />
                  <Button label="开始练习" variant="primary" size="sm" onClick={() => practicePaper(p)} />
                </div>
              </div>
            ))}
            {papers.length === 0 && <div className="text-sm text-steel-500">没有匹配的试卷，换个筛选条件试试。</div>}
          </div>
        </section>
      )}

      {tab === 'questions' && (
        <section className="panel p-5">
          <div className="mb-4 flex flex-wrap items-center gap-3">
            <Heading level={3}>专升本基础题库（共 {qTotal} 道）</Heading>
            <input value={qKeyword} onChange={(e) => { setQKeyword(e.target.value); setQPage(1) }}
              placeholder="搜索题干或题号" className="field ml-auto w-auto py-1.5 text-sm" />
            <select value={qDifficulty} onChange={(e) => { setQDifficulty(e.target.value); setQPage(1) }}
              className="field w-auto py-1.5 text-sm">
              <option value="">全部难度</option><option value="入门">入门</option><option value="简单">简单</option>
            </select>
          </div>
          <div className="space-y-2">
            {qs.map((q, i) => (
              <details key={q.id} className="rounded-xl border p-4" style={{
                borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)',
              }}>
                <summary className="cursor-pointer list-none text-sm text-text-primary">
                  <span className="mr-2 font-mono text-xs text-neon">{String((qPage - 1) * 12 + i + 1).padStart(2, '0')}</span>
                  <span className="tag-muted mr-2">{q.question_type}</span>
                  {q.question_content.slice(0, 90)}{q.question_content.length > 90 ? '…' : ''}
                </summary>
                <div className="mt-3 space-y-2 border-t pt-3" style={{ borderColor: 'var(--panel-line)' }}>
                  <div className="whitespace-pre-wrap text-sm text-text-primary">{q.question_content}</div>
                  {q.code_content && <pre className="code-block text-xs">{q.code_content}</pre>}
                  {optionsOf(q.options_json).length > 0 && (
                    <div className="space-y-1 text-sm text-steel-300">
                      {optionsOf(q.options_json).map((o, idx) => <div key={idx}>{o}</div>)}
                    </div>
                  )}
                  <div className="text-sm text-neon">答案：{q.correct_answer}</div>
                  {q.explanation && <div className="text-sm text-steel-400">解析：{q.explanation}</div>}
                </div>
              </details>
            ))}
          </div>
          <div className="mt-4 flex items-center justify-center gap-3">
            <button className="theme-toggle" disabled={qPage <= 1} onClick={() => setQPage((p) => p - 1)}>
              <ChevronLeft size={14} /> 上一页
            </button>
            <span className="text-xs text-steel-500">第 {qPage} / {Math.max(1, Math.ceil(qTotal / 12))} 页</span>
            <button className="theme-toggle" disabled={qPage * 12 >= qTotal} onClick={() => setQPage((p) => p + 1)}>
              下一页 <ChevronRight size={14} />
            </button>
          </div>
        </section>
      )}

      {tab === 'training' && (
        <section className="grid gap-4 md:grid-cols-2">
          <div className="panel p-6">
            <div className="mb-4 flex items-center gap-2">
              <span className="rounded-lg bg-progress/15 p-2 text-progress"><Play size={18} /></span>
              <Heading level={3}>专升本专项练习</Heading>
            </div>
            <Text type="supporting">从专升本基础题库随机抽题，只考考纲范围内的简单题。</Text>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <label className="text-xs text-steel-400">题量
                <input type="number" min={1} max={50} value={count}
                  onChange={(e) => setCount(Math.max(1, Math.min(50, Number(e.target.value) || 1)))}
                  className="field mt-1" />
              </label>
              <label className="text-xs text-steel-400">限时（分钟）
                <input type="number" min={1} max={180} value={minutes}
                  onChange={(e) => setMinutes(Math.max(1, Math.min(180, Number(e.target.value) || 1)))}
                  className="field mt-1" />
              </label>
            </div>
            <div className="mt-5">
              <Button label={busy ? '生成中…' : '开始专项练习'} variant="primary" onClick={startTraining} isLoading={busy} />
            </div>
          </div>
          <div className="panel p-6">
            <div className="mb-4 flex items-center gap-2">
              <span className="rounded-lg bg-challenge/15 p-2 text-challenge"><ClipboardCheck size={18} /></span>
              <Heading level={3}>专升本专项考试</Heading>
            </div>
            <Text type="supporting">按正式考试流程组卷，答案独立封存，交卷后出成绩报告。</Text>
            <div className="mt-5 grid grid-cols-2 gap-3">
              <label className="text-xs text-steel-400">题量
                <input type="number" min={1} max={50} value={count}
                  onChange={(e) => setCount(Math.max(1, Math.min(50, Number(e.target.value) || 1)))}
                  className="field mt-1" />
              </label>
              <label className="text-xs text-steel-400">考试时长（分钟）
                <input type="number" min={1} max={180} value={examMinutes}
                  onChange={(e) => setExamMinutes(Math.max(1, Math.min(180, Number(e.target.value) || 1)))}
                  className="field mt-1" />
              </label>
            </div>
            <div className="mt-5">
              <Button label={busy ? '组卷中…' : '生成专项考试'} variant="ghost" onClick={startExam} isLoading={busy} />
            </div>
          </div>
        </section>
      )}

      {openPaper && (
        <div className="fixed inset-0 z-[80] flex items-center justify-center bg-black/60 p-4" onClick={() => setOpenPaper(null)}>
          <div className="panel max-h-[86vh] w-full max-w-3xl overflow-y-auto p-6" onClick={(e) => e.stopPropagation()}>
            <div className="mb-4 flex items-start justify-between gap-4">
              <div>
                <div className="eyebrow mb-1">PAST PAPER · 真题回顾</div>
                <Heading level={3}>{openPaper.paper.paper.name}</Heading>
                <Text type="supporting">{openPaper.questions.length} 题 · 含参考答案与解析</Text>
              </div>
              <button className="theme-toggle" onClick={() => setOpenPaper(null)}><X size={14} /> 关闭</button>
            </div>
            <div className="space-y-4">
              {openPaper.questions.map((q, i) => (
                <div key={q.id} className="rounded-xl border p-4" style={{
                  borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)',
                }}>
                  <div className="mb-2 text-sm font-semibold text-text-primary">
                    {i + 1}. {q.question_content}
                    <span className="ml-2 tag-muted">{q.paper_score} 分</span>
                  </div>
                  {q.code_content && <pre className="code-block mb-2 text-xs">{q.code_content}</pre>}
                  {optionsOf(q.options_json).map((o, idx) => <div key={idx} className="text-xs text-steel-400">{o}</div>)}
                  <div className="mt-2 text-xs text-neon">答案：{q.correct_answer}</div>
                  {q.explanation && <div className="mt-1 text-xs text-steel-500">解析：{q.explanation}</div>}
                </div>
              ))}
            </div>
            <div className="mt-5 flex justify-end">
              <Button label="用这套卷开始练习" variant="primary"
                onClick={() => { const id = openPaper.paper.paper.id; setOpenPaper(null); practicePaper({ id } as Paper) }} />
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
