import { Heading } from '@astryxdesign/core/Heading'
import { useEffect, useMemo, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import {
  ArrowLeft, Bookmark, CheckCircle2, Lightbulb,
  AlertTriangle, Dumbbell, Terminal,
} from 'lucide-react'
import { learningApi } from '../api/client'
import { CatNote } from '../components/Brand'
import { CodeBreakdown } from '../components/CodeBreakdown'
import { Panel, useToast } from '../components/Layout'
import { TextbookItemCard } from '../components/TextbookItemCard'
import type { KnowledgePoint, TextbookItem } from '../types'

function parseArr(json: string): any[] {
  try { const v = JSON.parse(json); return Array.isArray(v) ? v : [] } catch { return [] }
}

export default function KnowledgeDetail() {
  const { kpId } = useParams()
  const navigate = useNavigate()
  const toast = useToast()
  const [kp, setKp] = useState<KnowledgePoint | null>(null)
  const [textbookItems, setTextbookItems] = useState<TextbookItem[]>([])
  const [practiceBusy, setPracticeBusy] = useState(false)

  const load = () => {
    if (!kpId) return
    learningApi.kp(kpId).then((r) => setKp(r.data)).catch((e) => toast(e.message, 'error'))
    learningApi.textbookItems({ kp_id: kpId }).then((r) => setTextbookItems(r.data.items || [])).catch(() => {})
  }
  useEffect(load, [kpId])

  const samples = useMemo(() => {
    if (!kp) return []
    const parsed = (parseArr(kp.examples_json) as any[])
      .map((ex, i) => ({
        title: (typeof ex === 'object' && ex?.title) || `示例 ${i + 1}`,
        code: typeof ex === 'string' ? ex : String(ex?.code || ''),
      }))
      .filter((s) => s.code.trim())
    return parsed.sort((a, b) => {
      const aTb = a.title.startsWith('【教材例题】') ? 0 : 1
      const bTb = b.title.startsWith('【教材例题】') ? 0 : 1
      return aTb - bTb
    })
  }, [kp])

  if (!kp) return <div className="panel p-8 text-xs text-steel-400">正在加载知识点...</div>

  const errors = parseArr(kp.common_errors_json)

  const markMastered = async () => {
    try {
      await learningApi.updateProgress(kp.id, { status: 'mastered', progress_pct: 100 })
      toast('已标记为掌握，获得 10 EXP', 'success')
      load()
    } catch (e) { toast((e as Error).message, 'error') }
  }

  const toggleFav = async () => {
    try {
      const r = await learningApi.toggleFavorite({ target_type: 'knowledge_point', target_id: kp.id })
      toast(r.data.message, 'success')
      load()
    } catch (e) { toast((e as Error).message, 'error') }
  }

  const startKpTextbookPractice = async (ids?: string[], title?: string) => {
    setPracticeBusy(true)
    try {
      const r = await learningApi.startTextbookPractice(
        ids?.length ? { question_ids: ids, title } : { kp_id: kp.id, title: `${kp.name} · 教材例题与作业` },
      )
      navigate(`/practice/session/${r.data.session_id}`)
    } catch (e) {
      toast((e as Error).message, 'error')
    } finally {
      setPracticeBusy(false)
    }
  }

  const tbExamples = textbookItems.filter((i) => i.kind === 'example')
  const tbHomeworks = textbookItems.filter((i) => i.kind === 'homework')

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <Link to={`/learning?chapter=${kp.chapter_id}`} className="mb-3 inline-flex items-center gap-1 text-xs text-steel-400 hover:text-neon">
            <ArrowLeft size={14} /> 返回本章节知识目录
          </Link>
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-mono text-xs text-steel-500">{kp.code}</span>
            <span className="tag">{kp.difficulty}</span>
            <span className="tag">预计 {kp.estimated_minutes} 分钟</span>
            <span className="tag">进度 {kp.progress_pct}%</span>
            {kp.mastered && <span className="tag-neon">已掌握</span>}
          </div>
          <Heading level={1}>{kp.name}</Heading>
          <p className="mt-1 max-w-3xl text-xs leading-6 text-steel-400">{kp.summary}</p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button className="btn-ghost" onClick={toggleFav}>
            <Bookmark size={15} fill={kp.favorited ? 'currentColor' : 'none'} />
            {kp.favorited ? '已收藏' : '收藏'}
          </button>
          <button className="btn-ghost" onClick={markMastered} disabled={kp.mastered}>
            <CheckCircle2 size={15} /> 标记掌握
          </button>
          {textbookItems.length > 0 ? (
            <button
              type="button"
              disabled={practiceBusy}
              onClick={() => startKpTextbookPractice()}
              className="btn-primary"
            >
              <Dumbbell size={15} /> 刷配套例题与作业 ({textbookItems.length})
            </button>
          ) : (
            <Link to="/practice/setup" className="btn-primary"><Dumbbell size={15} /> 去做配套练习</Link>
          )}
        </div>
      </div>

      {/* 第 1 步 · 知识体系讲解 */}
      <div className="space-y-2">
        <div className="eyebrow">STEP 01 // 知识体系讲解</div>
        <div className="grid gap-4 xl:grid-cols-[1.5fr_1fr]">
          <div className="space-y-4">
            <Panel title="核心概念">
              <div className="markdown-body whitespace-pre-wrap">{kp.core_concept_md}</div>
            </Panel>
            <Panel title="通俗解释">
              <div className="markdown-body whitespace-pre-wrap">{kp.explanation_md}</div>
            </Panel>
            <Panel title="语法结构" hint="可结合下方教材例题逐行对照">
              <div className="code-block text-neon-soft">{kp.syntax_md}</div>
            </Panel>
          </div>

          <div className="space-y-4">
            <Panel title="常见错误">
              {errors.length ? (
                <ul className="space-y-2">
                  {errors.map((e, i) => (
                    <li key={i} className="flex gap-2 text-xs leading-6 text-steel-400">
                      <AlertTriangle size={14} className="mt-1 shrink-0 text-amber-400" /> {e}
                    </li>
                  ))}
                </ul>
              ) : <p className="text-xs text-steel-500">暂无记录</p>}
            </Panel>
            <Panel title="学习提示">
              <div className="space-y-3">
                <CatNote>
                  学习闭环：先读懂核心概念 → 再看教材关键例题的逐行拆解 → 最后直接完成下方配套课后作业。
                </CatNote>
                <div className="flex gap-2 text-xs leading-6 text-steel-400">
                  <Lightbulb size={14} className="mt-1 shrink-0 text-neon" />
                  点击代码行或讲解卡片，代码与讲解会互相对照高亮。
                </div>
                <div className="flex gap-2 text-xs leading-6 text-steel-400">
                  <Terminal size={14} className="mt-1 shrink-0 text-neon" />
                  讲解由本地静态分析实时推演，不上传代码；想真跑一遍可去「AI 助手 · 代码实验室」。
                </div>
              </div>
            </Panel>
          </div>
        </div>
      </div>

      {/* 第 2 步 · 配套关键例题与逐行拆解 */}
      {(samples.length > 0 || tbExamples.length > 0) && (
        <div className="space-y-3">
          <div className="eyebrow">STEP 02 // 配套教材关键例题与代码逐行拆解</div>
          {samples.length > 0 && <CodeBreakdown samples={samples} name={kp.name} />}
          {tbExamples.length > 0 && (
            <Panel
              title="对应教材关键例题（可进题库实战）"
              hint="已同步收录到上方逐行拆解及练习题库，支持独立作答与参考解析"
            >
              <div className="space-y-3">
                {tbExamples.map((item) => (
                  <TextbookItemCard
                    key={item.id}
                    item={item}
                    showKpLink={false}
                    busy={practiceBusy}
                    onPractice={(it) => startKpTextbookPractice([it.id], `${kp.name} · ${it.title}`)}
                  />
                ))}
              </div>
            </Panel>
          )}
        </div>
      )}

      {/* 第 3 步 · 看完即练 · 配套课后作业 */}
      {tbHomeworks.length > 0 && (
        <div className="space-y-3">
          <div className="eyebrow">STEP 03 // 看完即练 · 配套教材课后作业</div>
          <Panel
            title="《C程序设计教程（第5版）》配套练习题"
            hint={`本知识点对应 ${tbHomeworks.length} 道课后作业，点击「去题库作答」可直接提交并计入学习记录`}
            action={
              <button
                type="button"
                disabled={practiceBusy}
                onClick={() => startKpTextbookPractice(
                  tbHomeworks.map((i) => i.id),
                  `${kp.name} · 配套课后作业`,
                )}
                className="btn-primary px-3 py-1.5 text-xs"
              >
                <Dumbbell size={13} /> 去做本知识点配套作业 ({tbHomeworks.length})
              </button>
            }
          >
            <div className="space-y-3">
              {tbHomeworks.map((item) => (
                <TextbookItemCard
                  key={item.id}
                  item={item}
                  showKpLink={false}
                  busy={practiceBusy}
                  onPractice={(it) => startKpTextbookPractice([it.id], `${kp.name} · ${it.title}`)}
                />
              ))}
            </div>
          </Panel>
        </div>
      )}
    </div>
  )
}
