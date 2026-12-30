import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  GraduationCap, CalendarCheck2, Flame, FileText, Search, Play,
  ClipboardCheck, ChevronLeft, ChevronRight, X, BookOpenCheck, MapPin, BookMarked,
} from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { Button } from '@astryxdesign/core/Button'
import { examsApi, learningApi, practiceApi, zsbApi } from '../api/client'
import { useToast } from '../components/Layout'
import { MascotMark } from '../components/Brand'
import { TextbookItemCard } from '../components/TextbookItemCard'
import type { AttemptStatus, TextbookItem, TextbookListResponse } from '../types'

type Paper = {
  id: string; name: string; year: string; region: string; school: string
  kind: string; note: string; question_count: number
  total_score: number; duration_minutes: number; attempts: number
  last_accuracy?: number | null; last_at?: string | null; tags: string[]
}
type Q = {
  id: string; question_id: string; question_type: string; difficulty: string
  question_content: string; code_content: string; options_json: string
  tags: string[]; correct_answer: string; explanation: string; paper_score?: number
  attempt?: AttemptStatus
}

function AttemptBadge({ attempt }: { attempt?: AttemptStatus }) {
  if (!attempt?.attempted) return <span className="tag-muted">未作答</span>
  if (attempt.last_is_correct === true) return <span className="tag-neon">已答对 · {attempt.attempt_count}次</span>
  if (attempt.last_is_correct === false) return <span className="tag-danger">曾答错 · {attempt.attempt_count}次</span>
  return <span className="tag-learn">已作答 · {attempt.attempt_count}次</span>
}

const TABS = [
  { key: 'beijing', label: '北京考区', icon: MapPin },
  { key: 'textbook', label: '教材刷题（谭浩强第5版）', icon: BookMarked },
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

type OptionItem = { key: string; label: string }

/** 选项统一成 { key, label }；兼容 [{key,text}] / [{key,content}] / ["A. ..."] 三种历史格式 */
function optionItems(raw: string): OptionItem[] {
  try {
    const v = JSON.parse(raw || '[]')
    if (!Array.isArray(v)) return []
    return v.map((o: any, i: number) => {
      if (typeof o === 'string') {
        const m = o.match(/^\s*([A-Za-z])[.、．]\s*(.*)$/)
        return m ? { key: m[1].toUpperCase(), label: m[2] } : { key: String.fromCharCode(65 + i), label: o }
      }
      return {
        key: String(o.key || o.option_key || String.fromCharCode(65 + i)).toUpperCase(),
        label: String(o.text || o.content || o.option_content || ''),
      }
    })
  } catch { return [] }
}

function optionsOf(raw: string): string[] {
  return optionItems(raw).map((o) => `${o.key}. ${o.label}`)
}

/* 编程题的 code_content 在部分题库里就是参考答案，展示前先剔除，避免作答区/预览区直接露答案 */
const canShowCode = (q: { code_content?: string; correct_answer?: string }) => {
  const code = (q.code_content || '').trim()
  if (!code) return false
  const ans = (q.correct_answer || '').trim()
  return !ans || code.replace(/\s+/g, '') !== ans.replace(/\s+/g, '')
}

const isMultiType = (t: string) => t.includes('多项')
const isChoiceType = (t: string) => t.includes('单项') || t.includes('多项') || t.includes('判断')
const isAutoGradable = (t: string) => /单项选择题|多项选择题|判断题|填空题|读程序写结果/.test(t)
const normAnswer = (s: string) => (s || '').trim().toUpperCase().replace(/\s+/g, '')
const asLetters = (s: string) => Array.from(new Set(normAnswer(s).replace(/[^A-Z]/g, '').split(''))).sort().join('')

function isAnswerCorrect(type: string, mine: string, correct: string): boolean {
  if (!mine) return false
  if (isMultiType(type)) return asLetters(mine) === asLetters(correct)
  return normAnswer(mine) === normAnswer(correct)
}

const ANSWER_HINT: Record<string, string> = {
  单项选择题: '先排除明显错误项，再回题干找限定词（“不正确”“至少”“最多”）。',
  多项选择题: '逐项独立判断，宁缺毋滥；少选、多选都不得分。',
  判断题: '重点盯绝对化表述（一定、全部、必然），再核对教材原话。',
  填空题: '先确定考点单位（关键字 / 运算符 / 数值），按原文写法填，不要改写。',
  读程序写结果: '按语句顺序手工推演，注意整数除法、自增先后与循环边界。',
  程序填空: '先看括号与变量配对，再顺着上下文推断缺失的表达式或语句。',
  编程题: '先写输入输出与边界处理，再补主逻辑；不会时先拿部分分。',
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
  const [qAttempted, setQAttempted] = useState(0)
  const [qPage, setQPage] = useState(1)
  const [qKeyword, setQKeyword] = useState('')
  const [qDifficulty, setQDifficulty] = useState('')
  const [qStatus, setQStatus] = useState('')
  const [bjSchool, setBjSchool] = useState('')
  const [bjTopic, setBjTopic] = useState('')
  const [bjPapers, setBjPapers] = useState<Paper[]>([])
  const [bjQs, setBjQs] = useState<Q[]>([])
  const [bjTotal, setBjTotal] = useState(0)
  const [bjAttempted, setBjAttempted] = useState(0)
  const [bjPage, setBjPage] = useState(1)
  const [openPaper, setOpenPaper] = useState<{ paper: any; questions: Q[] } | null>(null)
  const [paperAnswers, setPaperAnswers] = useState<Record<string, string>>({})
  const [paperSubmitted, setPaperSubmitted] = useState(false)
  const [paperSessionId, setPaperSessionId] = useState<string | null>(null)
  const [paperSyncBusy, setPaperSyncBusy] = useState(false)
  const [paperTab, setPaperTab] = useState<'answer' | 'hint' | 'key'>('answer')
  const paperOpenedAtRef = useRef<number>(Date.now())
  const [busy, setBusy] = useState(false)
  const [count, setCount] = useState(10)
  const [minutes, setMinutes] = useState(15)
  const [examMinutes, setExamMinutes] = useState(60)
  const [tbData, setTbData] = useState<TextbookListResponse | null>(null)
  const [tbChapter, setTbChapter] = useState('')
  const [tbKind, setTbKind] = useState<'all' | 'homework' | 'example'>('all')
  const [tbStatus, setTbStatus] = useState('')
  const [tbDiff, setTbDiff] = useState('')
  const [tbType, setTbType] = useState('')
  const [tbKeyword, setTbKeyword] = useState('')
  const [tbPage, setTbPage] = useState(1)
  const [tbCount, setTbCount] = useState(20)
  const [tbMinutes, setTbMinutes] = useState(30)

  const loadOverview = useCallback(() => {
    zsbApi.overview().then((r) => setOverview(r.data)).catch(() => {})
    zsbApi.checkin().then((r) => setCheckin(r.data)).catch(() => {})
  }, [])

  const loadPapers = useCallback(() => {
    zsbApi.papers({ year: year || undefined, keyword: keyword || undefined })
      .then((r) => { setPapers(r.data.items); setYears(r.data.years) })
      .catch((e) => toast(e.message, 'error'))
  }, [year, keyword, toast])

  const loadQuestions = useCallback(() => {
    if (tab !== 'questions') return
    zsbApi.questions({
      keyword: qKeyword || undefined,
      difficulty: qDifficulty || undefined,
      status: qStatus || undefined,
      page: qPage,
      size: 12,
    })
      .then((r) => {
        setQs(r.data.items)
        setQTotal(r.data.total)
        setQAttempted(r.data.attempted_count ?? 0)
      })
      .catch((e) => toast(e.message, 'error'))
  }, [tab, qKeyword, qDifficulty, qStatus, qPage, toast])

  const loadBeijingPapers = useCallback(() => {
    if (tab !== 'beijing') return
    zsbApi.papers({ region: '北京', school: bjSchool || undefined })
      .then((r) => setBjPapers(r.data.items))
      .catch((e) => toast(e.message, 'error'))
  }, [tab, bjSchool, toast])

  const loadBeijingQuestions = useCallback(() => {
    if (tab !== 'beijing') return
    zsbApi.questions({
      region: '北京',
      school: bjSchool || undefined,
      topic: bjTopic || undefined,
      keyword: qKeyword || undefined,
      difficulty: qDifficulty || undefined,
      status: qStatus || undefined,
      page: bjPage,
      size: 12,
    })
      .then((r) => {
        setBjQs(r.data.items)
        setBjTotal(r.data.total)
        setBjAttempted(r.data.attempted_count ?? 0)
      })
      .catch((e) => toast(e.message, 'error'))
  }, [tab, bjSchool, bjTopic, bjPage, qKeyword, qDifficulty, qStatus, toast])

  useEffect(() => { loadOverview() }, [loadOverview])

  useEffect(() => {
    if (tab !== 'textbook') return
    learningApi.textbookItems()
      .then((r) => setTbData(r.data))
      .catch((e) => toast((e as Error).message, 'error'))
  }, [tab, toast])

  useEffect(() => { loadPapers() }, [loadPapers])
  useEffect(() => { loadQuestions() }, [loadQuestions])
  useEffect(() => { loadBeijingPapers() }, [loadBeijingPapers])
  useEffect(() => { loadBeijingQuestions() }, [loadBeijingQuestions])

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
      setPaperAnswers({})
      setPaperSubmitted(false)
      setPaperSessionId(null)
      setPaperTab('answer')
      paperOpenedAtRef.current = Date.now()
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

  const tbFiltered = useMemo(() => {
    const items = tbData?.items || []
    const kw = tbKeyword.trim().toLowerCase()
    return items.filter((item) => {
      if (tbChapter && item.book_chapter !== tbChapter) return false
      if (tbKind !== 'all' && item.kind !== tbKind) return false
      if (tbStatus === 'unattempted' && item.attempt?.attempted) return false
      if (tbStatus === 'attempted' && !item.attempt?.attempted) return false
      if (tbStatus === 'wrong' && item.attempt?.last_is_correct !== false) return false
      if (tbDiff && item.difficulty !== tbDiff) return false
      if (tbType && item.question_type !== tbType) return false
      if (kw) {
        const hay = `${item.question_id} ${item.title} ${item.book_chapter} ${item.question_content} ${item.knowledge_point_name}`.toLowerCase()
        if (!hay.includes(kw)) return false
      }
      return true
    })
  }, [tbData, tbChapter, tbKind, tbStatus, tbDiff, tbType, tbKeyword])

  const tbTypes = useMemo(() => Array.from(new Set((tbData?.items || []).map((i) => i.question_type))), [tbData])
  const tbPageItems = tbFiltered.slice((tbPage - 1) * 12, tbPage * 12)

  const startTextbookDrill = async (mode: 'practice' | 'exam', singleIds?: string[], customTitle?: string) => {
    const ids = singleIds?.length ? singleIds : tbFiltered.map((i) => i.id)
    if (!ids.length) { toast('当前筛选条件下没有可刷的教材题目', 'error'); return }
    setBusy(true)
    try {
      const title = customTitle || `${tbChapter || '谭浩强《C程序设计教程（第5版）》'} · 专升本教材刷题`
      if (mode === 'exam') {
        const r = await learningApi.startTextbookExam({
          question_ids: ids,
          count: singleIds?.length ? singleIds.length : (tbCount === 0 ? ids.length : Math.min(tbCount, ids.length)),
          shuffle: !singleIds?.length,
          time_limit_minutes: tbMinutes || 45,
          title,
        })
        navigate(`/exams/session/${r.data.session_id}`)
      } else {
        const r = await learningApi.startTextbookPractice({
          question_ids: ids,
          count: singleIds?.length ? singleIds.length : (tbCount === 0 ? undefined : Math.min(tbCount, ids.length)),
          shuffle: !singleIds?.length && tbCount > 0 && tbCount < ids.length,
          time_limit_minutes: tbMinutes > 0 && !singleIds?.length ? tbMinutes : null,
          title,
        })
        navigate(`/practice/session/${r.data.session_id}`)
      }
    } catch (e) { toast((e as Error).message, 'error') }
    finally { setBusy(false) }
  }

  const paperQs = openPaper?.questions || []
  const answeredCount = paperQs.filter((q) => (paperAnswers[q.id] || '').trim()).length
  const objectiveQs = paperQs.filter((q) => isAutoGradable(q.question_type))
  const paperPossible = objectiveQs.reduce((sum, q) => sum + (q.paper_score || 0), 0)
  const paperEarned = paperSubmitted
    ? objectiveQs.reduce((sum, q) => sum + (isAnswerCorrect(q.question_type, paperAnswers[q.id] || '', q.correct_answer) ? (q.paper_score || 0) : 0), 0)
    : 0

  const submitPaper = async () => {
    if (!answeredCount || !openPaper) { toast('先答几道题再交卷', 'error'); return }
    setPaperSyncBusy(true)
    try {
      const durationSeconds = Math.max(1, Math.round((Date.now() - paperOpenedAtRef.current) / 1000))
      const r = await zsbApi.submitOnlinePaper(openPaper.paper.id, {
        answers: paperAnswers,
        duration_seconds: durationSeconds,
      })
      setPaperSessionId(r.data.session_id)
      setPaperSubmitted(true)
      setPaperTab('key')
      loadOverview()
      loadPapers()
      loadBeijingPapers()
      loadBeijingQuestions()
      loadQuestions()
      toast(`已同步保存至学习档案！答对 ${r.data.correct_count}/${r.data.total_count} 题，+${r.data.exp_gained} 经验`, 'success')
    } catch (e) {
      toast((e as Error).message, 'error')
    } finally {
      setPaperSyncBusy(false)
    }
  }
  const resetPaper = () => {
    setPaperAnswers({})
    setPaperSubmitted(false)
    setPaperSessionId(null)
    setPaperTab('answer')
    paperOpenedAtRef.current = Date.now()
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
        <div className="flex flex-wrap gap-5">
          <div>
            <div className="eyebrow mb-1">基础题 · 已刷</div>
            <div className="display-num text-neon">
              {overview?.practiced_zsb_count ?? 0}<span className="ml-1 text-sm text-steel-500">/ {overview?.question_count ?? '—'}</span>
            </div>
          </div>
          <div>
            <div className="eyebrow mb-1">真题卷 · 已做</div>
            <div className="display-num text-learn">
              {overview?.practiced_paper_count ?? 0}<span className="ml-1 text-sm text-steel-500">/ {overview?.paper_count ?? '—'}</span>
            </div>
          </div>
          <div><div className="eyebrow mb-1">连续打卡</div><div className="display-num text-challenge">{streak}<span className="ml-1 text-sm">天</span></div></div>
          <div className="flex items-end">
            <Link to="/archive" className="theme-toggle !border-neon/40 !text-neon">查看个人档案</Link>
          </div>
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
              {t.key === 'textbook' && overview?.textbook_count ? (
                <span className="font-mono text-xs opacity-80">{overview.textbook_count}</span>
              ) : null}
            </button>
          )
        })}
      </div>

      {tab === 'textbook' && (
        <div className="space-y-5">
          <section className="panel p-5">
            <div className="mb-4 flex flex-wrap items-start justify-between gap-4">
              <div>
                <div className="eyebrow mb-2">TEXTBOOK DRILL · 教材专项刷题专栏</div>
                <Heading level={3}>谭浩强《C程序设计教程（第5版）》刷题专区</Heading>
                <Text type="supporting">
                  同步全书第 1~10 章及拓展进阶专题（全部 C11 代码经 gcc 校验），既可按章节浏览每道例题与课后作业，也能一键抽取题量发起专升本限时刷题或模拟考试。
                </Text>
              </div>
              <div className="flex gap-5 text-center">
                <div><div className="eyebrow mb-1">教材全题</div><div className="display-num text-neon">{tbData?.total ?? overview?.textbook_count ?? '—'}</div></div>
                <div><div className="eyebrow mb-1">已刷进度</div><div className="display-num text-neon">{tbData?.total_practiced_count ?? overview?.practiced_textbook_count ?? 0}</div></div>
                <div><div className="eyebrow mb-1">课后作业</div><div className="display-num text-learn">{tbData?.homework_count ?? '—'}</div></div>
                <div><div className="eyebrow mb-1">关键例题</div><div className="display-num text-challenge">{tbData?.example_count ?? '—'}</div></div>
              </div>
            </div>

            <div className="mb-4 flex flex-wrap items-center gap-2">
              <span className="text-sm text-steel-400">教材章节</span>
              <button
                type="button"
                className={`theme-toggle ${!tbChapter ? '!border-neon/60 !text-neon' : ''}`}
                onClick={() => { setTbChapter(''); setTbPage(1) }}
              >
                全部章节 ({tbData?.total_practiced_count ?? 0}/{tbData?.total ?? 0})
              </button>
              {(tbData?.book_chapters || []).map((c) => (
                <button
                  key={c.name}
                  type="button"
                  className={`theme-toggle ${tbChapter === c.name ? '!border-neon/60 !text-neon' : ''}`}
                  onClick={() => { setTbChapter(tbChapter === c.name ? '' : c.name); setTbPage(1) }}
                >
                  {c.name} ({c.attempted_count ?? 0}/{c.total})
                </button>
              ))}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border p-3.5" style={{ borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.25)' }}>
              <div className="flex flex-wrap items-center gap-3">
                <label className="flex items-center gap-2 text-xs text-steel-400">
                  每次刷题量
                  <select value={tbCount} onChange={(e) => setTbCount(Number(e.target.value))} className="field w-auto py-1 text-xs">
                    <option value={10}>随机 10 题</option>
                    <option value={20}>随机 20 题</option>
                    <option value={30}>随机 30 题</option>
                    <option value={0}>全部匹配题 ({tbFiltered.length})</option>
                  </select>
                </label>
                <label className="flex items-center gap-2 text-xs text-steel-400">
                  限时
                  <select value={tbMinutes} onChange={(e) => setTbMinutes(Number(e.target.value))} className="field w-auto py-1 text-xs">
                    <option value={0}>不限时</option>
                    <option value={15}>15 分钟</option>
                    <option value={30}>30 分钟</option>
                    <option value={45}>45 分钟</option>
                    <option value={60}>60 分钟</option>
                  </select>
                </label>
              </div>
              <div className="flex flex-wrap gap-2">
                <Button
                  label={busy ? '组卷中…' : `开始教材刷题 (${tbCount === 0 ? tbFiltered.length : Math.min(tbCount, tbFiltered.length)} 题)`}
                  variant="primary"
                  size="sm"
                  isDisabled={!tbFiltered.length}
                  isLoading={busy}
                  onClick={() => startTextbookDrill('practice')}
                />
                <Button
                  label={busy ? '组卷中…' : '教材限时模拟考'}
                  variant="ghost"
                  size="sm"
                  isDisabled={!tbFiltered.length}
                  isLoading={busy}
                  onClick={() => startTextbookDrill('exam')}
                />
              </div>
            </div>
          </section>

          <section className="panel p-5">
            <div className="mb-4 flex flex-wrap items-center gap-2.5">
              <Heading level={3}>教材习题库（当前匹配 {tbFiltered.length} 道）</Heading>
              <div className="flex flex-wrap gap-1.5">
                {([
                  ['all', '全部'],
                  ['homework', '课后作业'],
                  ['example', '关键例题'],
                ] as const).map(([k, label]) => (
                  <button
                    key={k}
                    type="button"
                    onClick={() => { setTbKind(k); setTbPage(1) }}
                    className={`theme-toggle ${tbKind === k ? '!border-neon/60 !text-neon' : ''}`}
                  >
                    {label}
                  </button>
                ))}
              </div>
              <input
                value={tbKeyword}
                onChange={(e) => { setTbKeyword(e.target.value); setTbPage(1) }}
                placeholder="搜索题干、题号或知识点"
                className="field ml-auto w-auto py-1.5 text-sm"
              />
              <select value={tbStatus} onChange={(e) => { setTbStatus(e.target.value); setTbPage(1) }} className="field w-auto py-1.5 text-sm">
                <option value="">全部作答状态</option>
                <option value="unattempted">未作答</option>
                <option value="attempted">已作答</option>
                <option value="wrong">曾答错</option>
              </select>
              <select value={tbType} onChange={(e) => { setTbType(e.target.value); setTbPage(1) }} className="field w-auto py-1.5 text-sm">
                <option value="">全部题型</option>
                {tbTypes.map((t) => <option key={t} value={t}>{t}</option>)}
              </select>
              <select value={tbDiff} onChange={(e) => { setTbDiff(e.target.value); setTbPage(1) }} className="field w-auto py-1.5 text-sm">
                <option value="">全部难度</option>
                <option value="入门">入门</option>
                <option value="简单">简单</option>
                <option value="中等">中等</option>
                <option value="困难">困难</option>
              </select>
            </div>

            {!tbData ? (
              <div className="py-10 text-center text-sm text-steel-400">正在加载《C程序设计教程（第5版）》教材题库...</div>
            ) : tbPageItems.length ? (
              <div className="space-y-3">
                {tbPageItems.map((item: TextbookItem) => (
                  <TextbookItemCard
                    key={item.id}
                    item={item}
                    busy={busy}
                    onPractice={(it) => startTextbookDrill('practice', [it.id], `${it.book_chapter} · ${it.title}`)}
                  />
                ))}
              </div>
            ) : (
              <div className="py-10 text-center text-sm text-steel-500">当前筛选条件下没有匹配的教材习题，换个条件试试。</div>
            )}

            <div className="mt-4 flex items-center justify-center gap-3">
              <button className="theme-toggle" disabled={tbPage <= 1} onClick={() => setTbPage((p) => p - 1)}>
                <ChevronLeft size={14} /> 上一页
              </button>
              <span className="text-xs text-steel-500">
                第 {tbPage} / {Math.max(1, Math.ceil(tbFiltered.length / 12))} 页
              </span>
              <button className="theme-toggle" disabled={tbPage * 12 >= tbFiltered.length} onClick={() => setTbPage((p) => p + 1)}>
                下一页 <ChevronRight size={14} />
              </button>
            </div>
          </section>
        </div>
      )}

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
                <div><div className="eyebrow mb-1">北京已刷</div><div className="display-num text-neon">{overview?.practiced_bj_count ?? bjAttempted}</div></div>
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
                    {p.attempts > 0 ? (
                      <span className="tag-neon">
                        已做 {p.attempts} 次{typeof p.last_accuracy === 'number' ? ` · ${Math.round(p.last_accuracy * 100)}%` : ''}
                      </span>
                    ) : (
                      <span className="tag-muted">未作答</span>
                    )}
                  </div>
                  <div className="mb-2 text-sm font-semibold text-text-primary">{p.name}</div>
                  {p.note && <div className="mb-2 text-xs text-steel-400">{p.note}</div>}
                  <Text type="supporting">{p.question_count} 题 · {p.total_score} 分 · {p.duration_minutes} 分钟</Text>
                  <div className="mt-4 flex gap-2">
                    <Button label="在线作答" variant="ghost" size="sm" onClick={() => showPaper(p)} />
                    <Button label="开始练习" variant="primary" size="sm" onClick={() => practicePaper(p)} />
                  </div>
                </div>
              ))}
              {bjPapers.length === 0 && <Text type="supporting">正在生成北京模拟卷，稍后刷新即可看到。</Text>}
            </div>
          </section>

          <section className="panel p-5">
            <div className="mb-4 flex flex-wrap items-center gap-3">
              <Heading level={3}>北京专升本题库（共 {bjTotal} 道 · 已刷 {bjAttempted} 道）</Heading>
              <input value={qKeyword} onChange={(e) => { setQKeyword(e.target.value); setBjPage(1) }}
                placeholder="搜索题干" className="field ml-auto w-auto py-1.5" />
              <select value={qStatus} onChange={(e) => { setQStatus(e.target.value); setBjPage(1) }}
                className="field w-auto py-1.5">
                <option value="">全部状态</option>
                <option value="unattempted">未作答</option>
                <option value="attempted">已作答</option>
                <option value="wrong">曾答错</option>
              </select>
              <select value={qDifficulty} onChange={(e) => { setQDifficulty(e.target.value); setBjPage(1) }}
                className="field w-auto py-1.5">
                <option value="">全部难度</option><option value="入门">入门</option><option value="简单">简单</option>
              </select>
            </div>
            <div className="space-y-2">
              {bjQs.map((q, i) => (
                <details key={q.id} className="rounded-xl border p-4" style={{ borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)' }}>
                  <summary className="flex cursor-pointer list-none flex-wrap items-center gap-2 text-sm text-text-primary">
                    <span className="font-mono text-xs text-neon">{String((bjPage - 1) * 12 + i + 1).padStart(2, '0')}</span>
                    <span className="tag-muted">{q.question_type}</span>
                    <AttemptBadge attempt={q.attempt} />
                    <span className="min-w-0 flex-1">{q.question_content.slice(0, 90)}{q.question_content.length > 90 ? '…' : ''}</span>
                  </summary>
                  <div className="mt-3 space-y-2 border-t pt-3" style={{ borderColor: 'var(--panel-line)' }}>
                    <div className="whitespace-pre-wrap text-sm text-text-primary">{q.question_content}</div>
                    {canShowCode(q) && <pre className="code-block text-sm">{q.code_content}</pre>}
                    {optionsOf(q.options_json).length > 0 && (
                      <div className="space-y-1 text-sm text-steel-300">
                        {optionsOf(q.options_json).map((o, idx) => <div key={idx}>{o}</div>)}
                      </div>
                    )}
                    <div className="flex flex-wrap gap-1">{(q.tags || []).map((t) => <span key={t} className="tag-muted">{t}</span>)}</div>
                  <details className="mt-1">
                    <summary className="cursor-pointer text-xs font-medium text-learn">查看答案与解析</summary>
                    <div className="mt-2 space-y-1 rounded-lg border p-2.5" style={{ borderColor: 'var(--panel-line)' }}>
                      <div className="text-sm text-neon">答案：{q.correct_answer}</div>
                      {q.explanation && <div className="text-sm text-steel-400">解析：{q.explanation}</div>}
                    </div>
                  </details>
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
                <div className="mb-2 flex flex-wrap items-center gap-2">
                  <span className="tag-challenge">{p.year} · {p.region}</span>
                  {p.attempts > 0 ? (
                    <span className="tag-neon">
                      已做 {p.attempts} 次{typeof p.last_accuracy === 'number' ? ` · ${Math.round(p.last_accuracy * 100)}%` : ''}
                    </span>
                  ) : (
                    <span className="tag-muted">未作答</span>
                  )}
                </div>
                <div className="mb-2 text-sm font-semibold text-text-primary">{p.name}</div>
                <Text type="supporting">{p.question_count} 题 · {p.total_score} 分 · {p.duration_minutes} 分钟 · 基础难度</Text>
                {p.note && <div className="mt-2 text-xs text-steel-400">{p.note}</div>}
                <div className="mt-4 flex gap-2">
                  <Button label="在线作答" variant="ghost" size="sm" onClick={() => showPaper(p)} />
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
            <Heading level={3}>专升本基础题库（共 {qTotal} 道 · 已刷 {qAttempted} 道）</Heading>
            <input value={qKeyword} onChange={(e) => { setQKeyword(e.target.value); setQPage(1) }}
              placeholder="搜索题干或题号" className="field ml-auto w-auto py-1.5 text-sm" />
            <select value={qStatus} onChange={(e) => { setQStatus(e.target.value); setQPage(1) }}
              className="field w-auto py-1.5 text-sm">
              <option value="">全部状态</option>
              <option value="unattempted">未作答</option>
              <option value="attempted">已作答</option>
              <option value="wrong">曾答错</option>
            </select>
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
                <summary className="flex cursor-pointer list-none flex-wrap items-center gap-2 text-sm text-text-primary">
                  <span className="font-mono text-xs text-neon">{String((qPage - 1) * 12 + i + 1).padStart(2, '0')}</span>
                  <span className="tag-muted">{q.question_type}</span>
                  <AttemptBadge attempt={q.attempt} />
                  <span className="min-w-0 flex-1">{q.question_content.slice(0, 90)}{q.question_content.length > 90 ? '…' : ''}</span>
                </summary>
                <div className="mt-3 space-y-2 border-t pt-3" style={{ borderColor: 'var(--panel-line)' }}>
                  <div className="whitespace-pre-wrap text-sm text-text-primary">{q.question_content}</div>
                  {canShowCode(q) && <pre className="code-block text-xs">{q.code_content}</pre>}
                  {optionsOf(q.options_json).length > 0 && (
                    <div className="space-y-1 text-sm text-steel-300">
                      {optionsOf(q.options_json).map((o, idx) => <div key={idx}>{o}</div>)}
                    </div>
                  )}
                  <details className="mt-1">
                    <summary className="cursor-pointer text-xs font-medium text-learn">查看答案与解析</summary>
                    <div className="mt-2 space-y-1 rounded-lg border p-2.5" style={{ borderColor: 'var(--panel-line)' }}>
                      <div className="text-sm text-neon">答案：{q.correct_answer}</div>
                      {q.explanation && <div className="text-sm text-steel-400">解析：{q.explanation}</div>}
                    </div>
                  </details>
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
        <div className="fixed inset-0 z-[80] flex items-start justify-center overflow-y-auto bg-black/60 p-3 sm:p-6"
          onClick={() => setOpenPaper(null)}>
          <div className="panel my-4 w-full max-w-5xl p-5 sm:p-6" onClick={(e) => e.stopPropagation()}>
            <div className="mb-4 flex flex-wrap items-start justify-between gap-3">
              <div className="min-w-0">
                <div className="eyebrow mb-1">PAST PAPER · 在线作答</div>
                <Heading level={3}>{openPaper.paper.name}</Heading>
                <Text type="supporting">
                  {paperQs.length} 题 · {openPaper.paper.total_score} 分 · {openPaper.paper.duration_minutes} 分钟
                  · 答案与解析在交卷后开放
                </Text>
              </div>
              <button className="theme-toggle" onClick={() => setOpenPaper(null)}><X size={14} /> 关闭</button>
            </div>

            <div className="seg-tabs mb-4">
              {([
                { k: 'answer', label: '作答区', extra: `${answeredCount}/${paperQs.length}` },
                { k: 'hint', label: '提示区', extra: '只看思路' },
                { k: 'key', label: '答案与解析', extra: paperSubmitted ? '已开放' : '交卷后开放' },
              ] as const).map((t) => (
                <button key={t.k} className="seg-tab" data-active={paperTab === t.k} onClick={() => setPaperTab(t.k)}>
                  {t.label}<span className="ml-1 font-mono text-[11px] text-steel-500">{t.extra}</span>
                </button>
              ))}
            </div>

            {paperTab === 'answer' && (
              <div className="space-y-4">
                {paperQs.map((q, i) => (
                  <div key={q.id} className="rounded-xl border p-4" style={{
                    borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.24)',
                  }}>
                    <div className="mb-2 flex flex-wrap items-start gap-2 text-sm font-semibold text-text-primary">
                      <span className="min-w-0 flex-1">{i + 1}. {q.question_content}</span>
                      <span className="tag-muted">{q.paper_score} 分</span>
                    </div>
                    {canShowCode(q) && <pre className="code-block mb-3 text-xs">{q.code_content}</pre>}
                    {isChoiceType(q.question_type) ? (
                      <div className="space-y-2">
                        {optionItems(q.options_json).map((o) => {
                          const cur = paperAnswers[q.id] || ''
                          const checked = isMultiType(q.question_type) ? cur.split('').includes(o.key) : cur === o.key
                          return (
                            <label key={o.key} className={`flex cursor-pointer items-start gap-2 rounded-lg border px-3 py-2 text-sm transition ${
                              checked ? 'border-neon/60 bg-neon/10 text-text-primary'
                                : 'border-ink-700/60 text-steel-300 hover:border-neon/30'
                            }`}>
                              <input type={isMultiType(q.question_type) ? 'checkbox' : 'radio'} name={q.id} checked={checked}
                                onChange={() => {
                                  if (isMultiType(q.question_type)) {
                                    const picked = new Set(cur.split('').filter(Boolean))
                                    if (picked.has(o.key)) picked.delete(o.key)
                                    else picked.add(o.key)
                                    setPaperAnswers((prev) => ({ ...prev, [q.id]: Array.from(picked).sort().join('') }))
                                  } else {
                                    setPaperAnswers((prev) => ({ ...prev, [q.id]: o.key }))
                                  }
                                }}
                                className="mt-1 shrink-0" style={{ accentColor: 'rgb(var(--c-neon))' }} />
                              <span><span className="mr-1.5 font-mono text-xs text-steel-500">{o.key}</span>{o.label}</span>
                            </label>
                          )
                        })}
                      </div>
                    ) : (
                      <textarea value={paperAnswers[q.id] || ''}
                        onChange={(e) => setPaperAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                        placeholder={q.question_type.includes('编程') ? '在这里写出完整 C 代码…' : '填写你的答案…'}
                        className={`field font-mono text-sm ${q.question_type.includes('编程') ? 'min-h-[180px]' : 'min-h-[84px]'}`} />
                    )}
                  </div>
                ))}
              </div>
            )}

            {paperTab === 'hint' && (
              <div className="space-y-3">
                <div className="rounded-xl border border-learn/30 p-3 text-sm text-steel-400" style={{ background: 'rgb(var(--c-learn) / 0.06)' }}>
                  提示区只给考点和思路，不含答案。先自己写，卡住再来这里找方向；交卷后到「答案与解析」对照。
                </div>
                {paperQs.map((q, i) => (
                  <div key={q.id} className="rounded-xl border p-4" style={{ borderColor: 'var(--panel-line)' }}>
                    <div className="text-sm font-semibold text-text-primary">
                      <span className="mr-2 font-mono text-xs text-steel-500">{i + 1}.</span>
                      <span className="tag-muted mr-2">{q.question_type}</span>
                      {q.question_content.slice(0, 70)}{q.question_content.length > 70 ? '…' : ''}
                    </div>
                    {(q.tags || []).length > 0 && (
                      <div className="mt-2 flex flex-wrap gap-1">{q.tags.map((t) => <span key={t} className="tag-muted">{t}</span>)}</div>
                    )}
                    <div className="mt-2 text-sm text-learn">
                      {ANSWER_HINT[q.question_type] || '先审题划出关键字，再按考点回忆语法规则。'}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {paperTab === 'key' && (
              !paperSubmitted ? (
                <div className="flex flex-col items-center gap-3 py-14 text-center">
                  <ClipboardCheck size={26} className="text-steel-500" />
                  <div className="text-sm text-steel-500">答案区在交卷后开放，避免边做边看答案。</div>
                  <Button label="交卷并查看答案" variant="primary" onClick={submitPaper} />
                </div>
              ) : (
                <div className="space-y-3">
                  <div className="rounded-xl border border-neon/30 p-4" style={{ background: 'rgb(var(--c-neon) / 0.06)' }}>
                    <div className="text-xs text-steel-500">客观题得分（编程题 / 程序填空需自评）</div>
                    <div className="mt-1 font-mono text-2xl font-semibold text-neon">
                      {paperEarned}<span className="text-sm text-steel-500"> / {paperPossible} 分</span>
                    </div>
                    <div className="mt-1 text-xs text-steel-500">已答 {answeredCount} / {paperQs.length} 题</div>
                  </div>
                  {paperQs.map((q, i) => {
                    const mine = paperAnswers[q.id] || ''
                    const auto = isAutoGradable(q.question_type)
                    const ok = auto && isAnswerCorrect(q.question_type, mine, q.correct_answer)
                    return (
                      <div key={q.id} className="rounded-xl border p-4" style={{
                        borderColor: auto ? `rgb(var(--c-${ok ? 'neon' : 'danger'}) / 0.4)` : 'var(--panel-line)',
                      }}>
                        <div className="flex flex-wrap items-start gap-2 text-sm font-semibold text-text-primary">
                          <span className="min-w-0 flex-1">{i + 1}. {q.question_content}</span>
                          {auto ? <span className={ok ? 'tag-neon' : 'tag-danger'}>{ok ? '答对' : '答错'}</span>
                            : <span className="tag-muted">需自评</span>}
                        </div>
                        <div className="mt-2 space-y-1 text-sm">
                          <div className="text-steel-500">你的答案：<span className="text-text-primary">{mine || '（未作答）'}</span></div>
                          <div className="text-neon">正确答案：{q.correct_answer}</div>
                          {q.explanation && <div className="text-steel-400">解析：{q.explanation}</div>}
                        </div>
                      </div>
                    )
                  })}
                </div>
              )
            )}

            <div className="mt-5 flex flex-wrap items-center justify-between gap-2 border-t pt-4" style={{ borderColor: 'var(--panel-line)' }}>
              <span className="text-xs text-steel-500">
                已答 {answeredCount} / {paperQs.length} 题
                {paperSubmitted ? ` · 客观题 ${paperEarned}/${paperPossible} 分 · 已同步至档案` : ''}
              </span>
              <div className="flex flex-wrap gap-2">
                {paperSubmitted && paperSessionId && (
                  <Link to={`/practice/result/${paperSessionId}`} className="theme-toggle !border-neon/50 !text-neon">
                    查看档案报告
                  </Link>
                )}
                {paperSubmitted && <Button label="重做这套卷" variant="ghost" size="sm" onClick={resetPaper} />}
                {!paperSubmitted && (
                  <Button
                    label={paperSyncBusy ? '提交同步中…' : '交卷批改并同步'}
                    variant="primary"
                    size="sm"
                    isLoading={paperSyncBusy}
                    onClick={submitPaper}
                  />
                )}
                <Button label="用这套卷正式练习" variant="ghost" size="sm"
                  onClick={() => { const id = openPaper.paper.id; setOpenPaper(null); practicePaper({ id } as Paper) }} />
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
