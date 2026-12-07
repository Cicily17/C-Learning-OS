import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { BookMarked, BookOpen, ChevronRight, CircleCheck, Code2, Dumbbell, Search } from 'lucide-react'
import { learningApi } from '../api/client'
import { EmptyState, PageHeader, Panel, ProgressBar, useToast } from '../components/Layout'
import type { Chapter, KnowledgePoint } from '../types'

export default function Learning() {
  const navigate = useNavigate()
  const toast = useToast()
  const [chapters, setChapters] = useState<Chapter[]>([])
  const [kps, setKps] = useState<KnowledgePoint[]>([])
  const [keyword, setKeyword] = useState('')
  const [params] = useSearchParams()
  const [chapterId, setChapterId] = useState<string>(params.get('chapter') || '')
  const [practiceBusy, setPracticeBusy] = useState(false)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const fromQuery = params.get('chapter')
    if (fromQuery) setChapterId(fromQuery)
  }, [params])

  useEffect(() => {
    Promise.all([learningApi.chapters(), learningApi.kps()])
      .then(([c, k]) => {
        setChapters(c.data)
        setKps(k.data)
      })
      .catch((e) => toast((e as Error).message, 'error'))
      .finally(() => setLoading(false))
  }, [])

  const filtered = useMemo(() => kps.filter((kp) => {
    if (chapterId && kp.chapter_id !== chapterId) return false
    if (keyword) {
      const q = keyword.toLowerCase()
      const exTitles = (kp.textbook_example_titles || []).join(' ').toLowerCase()
      return (
        kp.name.toLowerCase().includes(q)
        || kp.summary.toLowerCase().includes(q)
        || kp.code.toLowerCase().includes(q)
        || exTitles.includes(q)
      )
    }
    return true
  }), [kps, keyword, chapterId])

  const totalEx = useMemo(() => kps.reduce((acc, k) => acc + (k.textbook_example_count || 0), 0), [kps])
  const totalHw = useMemo(() => kps.reduce((acc, k) => acc + (k.textbook_homework_count || 0), 0), [kps])
  const activeChapter = chapters.find((c) => c.id === chapterId)

  const startChapterPractice = async () => {
    setPracticeBusy(true)
    try {
      const title = activeChapter
        ? `${activeChapter.name} · 教材同步例题与作业`
        : '《C程序设计教程（第5版）》全书同步练习'
      const r = await learningApi.startTextbookPractice({
        chapter_id: chapterId || undefined,
        title,
      })
      navigate(`/practice/session/${r.data.session_id}`)
    } catch (e) {
      toast((e as Error).message, 'error')
    } finally {
      setPracticeBusy(false)
    }
  }

  if (loading) return <div className="panel p-8 text-sm text-steel-400">正在加载知识体系...</div>

  return (
    <div className="space-y-5">
      <PageHeader
        eyebrow="KNOWLEDGE CENTER // 知识课堂"
        title="C 语言知识体系与教材同步训练"
        description={`共 ${chapters.length} 个章节、${kps.length} 个知识点；每个知识点均已一一对应《C程序设计教程（第5版）》关键例题（${totalEx} 道）与课后作业（${totalHw} 道），读完即练。`}
        aside={
          <div className="flex flex-wrap items-center gap-2">
            <span className="tag-learn"><BookOpen size={12} className="mr-1" /> {chapters.length} 个章节</span>
            <span className="tag-neon"><BookMarked size={12} className="mr-1" /> 例题 {totalEx} · 作业 {totalHw}</span>
            <span className="tag"><CircleCheck size={12} className="mr-1" /> {kps.filter((k) => k.mastered).length} 个已掌握</span>
          </div>
        }
      />

      <div className="grid gap-4 lg:grid-cols-[260px_1fr]">
        <Panel title="章节目录">
          <div className="space-y-1">
            <button
              onClick={() => setChapterId('')}
              className={`flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left text-sm transition ${
                !chapterId ? 'bg-neon/10 text-neon' : 'text-steel-400 hover:bg-ink-800/60'
              }`}
            >
              <span>全部章节</span>
              <span className="text-xs text-steel-500">{kps.length}</span>
            </button>
            {chapters.map((ch) => (
              <button
                key={ch.id}
                onClick={() => setChapterId(ch.id)}
                className={`flex w-full items-center justify-between rounded-lg px-3 py-2.5 text-left text-sm transition ${
                  chapterId === ch.id ? 'bg-neon/10 text-neon' : 'text-steel-400 hover:bg-ink-800/60'
                }`}
              >
                <span className="flex min-w-0 flex-1 items-center gap-2">
                  <span className="shrink-0 font-mono text-[11px] text-steel-500">{ch.code}</span>
                  <span className="truncate">{ch.name}</span>
                </span>
                <span className="shrink-0 pl-2 text-xs text-steel-500">{ch.kp_count}</span>
              </button>
            ))}
          </div>
        </Panel>

        <div className="space-y-4">
          <Panel
            title="知识点与教材例题检索"
            action={
              <button
                type="button"
                disabled={practiceBusy || !filtered.length}
                onClick={startChapterPractice}
                className="btn-primary px-3 py-1.5 text-xs"
              >
                <Dumbbell size={13} /> {activeChapter ? '刷本章节例题与作业' : '刷全部教材同步题'}
              </button>
            }
          >
            <div className="relative">
              <Search size={15} className="absolute left-3 top-2.5 text-steel-500" />
              <input
                className="field pl-9"
                placeholder="搜索知识点名称、编号、摘要或对应教材例题..."
                value={keyword}
                onChange={(e) => setKeyword(e.target.value)}
              />
            </div>
            <div className="mt-3 flex items-center justify-between text-xs text-steel-500">
              <span>当前显示 {filtered.length} 个知识点（均含一一对应教材例题与作业）</span>
              {chapterId && <button className="text-neon hover:underline" onClick={() => setChapterId('')}>清除章节筛选</button>}
            </div>
          </Panel>

          <Panel title={activeChapter ? `${activeChapter.code} ${activeChapter.name} · 知识点与配套例题` : '知识点列表（一一对应教材例题与作业）'}>
            {filtered.length ? (
              <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
                {filtered.map((kp) => {
                  const ch = chapters.find((c) => c.id === kp.chapter_id)
                  const exCount = kp.textbook_example_count || 0
                  const hwCount = kp.textbook_homework_count || 0
                  const firstTitle = kp.textbook_example_titles?.[0]
                  return (
                    <Link
                      key={kp.id}
                      to={`/learning/${kp.chapter_id}/${kp.id}`}
                      className="group flex flex-col rounded-xl border border-ink-700/60 bg-ink-900/40 p-4 transition duration-200 hover:-translate-y-0.5 hover:border-learn/40 hover:bg-ink-800/50"
                    >
                      <div className="mb-2 flex items-center justify-between">
                        <span className="font-mono text-xs text-steel-500">{kp.code}</span>
                        <span className="tag">{kp.difficulty}</span>
                      </div>
                      <div className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-text-primary group-hover:text-neon">
                        {kp.mastered ? <CircleCheck size={14} className="shrink-0 text-neon" /> : <BookOpen size={14} className="shrink-0 text-steel-500" />}
                        <span className="truncate">{kp.name}</span>
                      </div>
                      <p className="mb-3 line-clamp-2 text-xs leading-5 text-steel-500">{kp.summary}</p>

                      {(exCount > 0 || hwCount > 0) && (
                        <div className="mb-3 rounded-lg border border-ink-700/50 bg-ink-950/45 px-2.5 py-2 text-[11px]">
                          <div className="flex items-center justify-between gap-2 text-neon">
                            <span className="inline-flex min-w-0 items-center gap-1 truncate">
                              <Code2 size={11} className="shrink-0" />
                              <span className="truncate">例题：{firstTitle || '同步例题'}</span>
                            </span>
                            <span className="shrink-0 font-mono text-[10px] text-steel-400">
                              例{exCount}/练{hwCount}
                            </span>
                          </div>
                        </div>
                      )}

                      <div className="mt-auto">
                        <div className="mb-1.5 flex justify-between text-xs text-steel-500">
                          <span className="truncate">{ch?.name}</span>
                          <span>{kp.progress_pct}%</span>
                        </div>
                        <ProgressBar value={kp.progress_pct} />
                        <div className="mt-2 flex items-center justify-between text-xs text-steel-500">
                          <span>{kp.mastered ? '已掌握' : kp.progress_status === 'in_progress' ? '学习中' : '未开始'}</span>
                          <ChevronRight size={12} className="text-steel-600 group-hover:text-neon" />
                        </div>
                      </div>
                    </Link>
                  )
                })}
              </div>
            ) : <EmptyState text="没有匹配的知识点，试试其他关键词" />}
          </Panel>
        </div>
      </div>
    </div>
  )
}
