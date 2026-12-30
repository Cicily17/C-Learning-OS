import { useEffect, useRef, useState } from 'react'
import { Bot, Bug, Code2, Lightbulb, RotateCcw, Send, Sparkles } from 'lucide-react'
import { aiApi } from '../api/client'
import { CatAvatar } from './Brand'
import { Panel, useToast } from './Layout'

type Msg = { role: 'user' | 'ai'; text: string; source?: string }

interface Props {
  questionCode: string
  questionText: string
  code?: string
  error?: string
  topic?: string
}

/** 练习模式右侧 AI 学习助手（仅在 mode === 'practice' 挂载，考试模式不渲染）。 */
export function PracticeAiPanel({
  questionCode,
  questionText,
  code = '',
  error = '',
  topic = '',
}: Props) {
  const toast = useToast()
  const [input, setInput] = useState('')
  const [busy, setBusy] = useState(false)
  const [configured, setConfigured] = useState<boolean | null>(null)
  const [messages, setMessages] = useState<Msg[]>([
    {
      role: 'ai',
      text: '你好！练习过程中随时可以让我帮你分析当前代码、排查报错或梳理本题思路（仅练习模式可用）。',
      source: 'local',
    },
  ])
  const listRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    aiApi.config()
      .then((r) => setConfigured(!!r.data?.configured))
      .catch(() => setConfigured(false))
  }, [])

  useEffect(() => {
    const el = listRef.current
    if (el) el.scrollTop = el.scrollHeight
  }, [messages, busy])

  const send = async (
    displayPrompt: string,
    opts?: { attachCode?: boolean; attachError?: boolean; attachQuestion?: boolean; attachTopic?: boolean },
  ) => {
    const text = displayPrompt.trim()
    if (!text || busy) return
    setMessages((prev) => [...prev, { role: 'user', text }])
    setInput('')
    setBusy(true)
    try {
      const r = await aiApi.chat({
        mode: 'practice',
        question: opts?.attachQuestion === false ? text : `${questionText.slice(0, 1200)}\n\n用户提问：${text}`,
        code: opts?.attachCode !== false && code.trim() ? code : undefined,
        error: opts?.attachError && error.trim() ? error : undefined,
        topic: opts?.attachTopic !== false && topic ? topic : undefined,
      })
      setMessages((prev) => [...prev, { role: 'ai', text: r.data.answer, source: r.data.source }])
    } catch (e) {
      const msg = (e as Error).message || 'AI 助手暂时无法响应'
      toast(msg, 'error')
      setMessages((prev) => [...prev, { role: 'ai', text: msg, source: 'error' }])
    } finally {
      setBusy(false)
    }
  }

  const clear = () => {
    setMessages([
      {
        role: 'ai',
        text: `已切换到 ${questionCode}，你可以继续问代码分析、语法或报错问题。`,
        source: 'local',
      },
    ])
  }

  return (
    <Panel
      title="AI 学习助手"
      action={
        <div className="flex items-center gap-2">
          <span className="tag-ai">
            <Sparkles size={11} className="mr-1" />
            {configured ? 'AI 模型' : '规则引擎'}
          </span>
          <button
            type="button"
            title="清空对话"
            onClick={clear}
            className="text-steel-500 transition hover:text-neon"
          >
            <RotateCcw size={13} />
          </button>
        </div>
      }
      className="flex flex-col"
    >
      <div className="mb-2.5 flex items-center justify-between text-[11px] text-steel-500">
        <span className="inline-flex items-center gap-1">
          <Bot size={12} className="text-ai" /> 练习模式专属 · 同步当前题号 <span className="font-mono text-steel-300">{questionCode}</span>
        </span>
      </div>

      <div className="mb-3 grid grid-cols-2 gap-1.5">
        <button
          type="button"
          disabled={busy}
          onClick={() => send('请分析我当前代码的结构、潜在缺陷与改进建议。', { attachCode: true, attachQuestion: true })}
          className="btn-ghost justify-start px-2.5 py-1.5 text-[11px]"
        >
          <Code2 size={12} className="shrink-0 text-neon" /> 分析当前代码
        </button>
        <button
          type="button"
          disabled={busy}
          onClick={() => send(
            error.trim()
              ? `运行代码遇到如下报错，请帮我解读原因和修改方法：\n${error}`
              : '请帮我排查这道题常见的编译报错、边界条件和指针/数组陷阱。',
            { attachCode: true, attachError: true },
          )}
          className="btn-ghost justify-start px-2.5 py-1.5 text-[11px]"
        >
          <Bug size={12} className="shrink-0 text-challenge" /> {error.trim() ? '解读当前报错' : '排查常见陷阱'}
        </button>
        <button
          type="button"
          disabled={busy}
          onClick={() => send('请结合题干帮我梳理解题思路和步骤，先不直接给答案。', { attachCode: false, attachQuestion: true })}
          className="btn-ghost justify-start px-2.5 py-1.5 text-[11px]"
        >
          <Lightbulb size={12} className="shrink-0 text-ai" /> 梳理本题思路
        </button>
        <button
          type="button"
          disabled={busy}
          onClick={() => send(`请讲解「${topic || 'C语言核心语法'}」的关键概念与易错点。`, { attachCode: false, attachQuestion: false, attachTopic: true })}
          className="btn-ghost justify-start px-2.5 py-1.5 text-[11px]"
        >
          <Sparkles size={12} className="shrink-0 text-learn" /> 讲解核心考点
        </button>
      </div>

      <div
        ref={listRef}
        className="mb-3 h-[340px] space-y-2.5 overflow-y-auto rounded-lg border border-ink-700/60 bg-ink-950/50 p-3"
      >
        {messages.map((m, i) => (
          <div key={i} className={`flex items-end gap-2 ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            {m.role === 'ai' && <CatAvatar size={22} className="mb-0.5 shrink-0" />}
            <div
              className={`max-w-[88%] whitespace-pre-wrap rounded-xl border px-2.5 py-2 text-xs leading-5 ${
                m.role === 'user'
                  ? 'rounded-br-sm border-neon/35 bg-neon/10 text-neon'
                  : m.source === 'error'
                    ? 'rounded-bl-sm border-danger/35 bg-danger/10 text-danger'
                    : 'rounded-bl-sm border-ink-700/60 bg-ink-900/60 text-steel-300'
              }`}
            >
              {m.text}
            </div>
          </div>
        ))}
        {busy && (
          <div className="flex items-end gap-2">
            <CatAvatar size={22} className="mb-0.5 shrink-0" />
            <div className="rounded-xl rounded-bl-sm border border-ink-700/60 bg-ink-900/60 px-2.5 py-2 text-xs text-steel-500">
              编译猫正在思考<span className="animate-pulse-soft">…</span>
            </div>
          </div>
        )}
      </div>

      <div className="flex gap-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault()
              send(input, { attachCode: true, attachError: !!error.trim(), attachQuestion: true })
            }
          }}
          placeholder="问语法、逻辑或贴报错..."
          className="field min-w-0 flex-1 py-1.5 text-xs"
        />
        <button
          type="button"
          disabled={busy || !input.trim()}
          onClick={() => send(input, { attachCode: true, attachError: !!error.trim(), attachQuestion: true })}
          className="btn-primary shrink-0 px-3 py-1.5 text-xs"
        >
          <Send size={13} />
        </button>
      </div>
    </Panel>
  )
}
