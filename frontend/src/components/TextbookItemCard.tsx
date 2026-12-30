import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { Highlight, themes } from 'prism-react-renderer'
import { BookOpen, ChevronDown, ChevronUp, Code2, Dumbbell, Eye } from 'lucide-react'
import { AnswerText } from './AnswerText'
import { useAppTheme } from '../theme'
import type { AttemptStatus, TextbookItem } from '../types'

function TextbookAttemptTag({ attempt }: { attempt?: AttemptStatus }) {
  if (!attempt?.attempted) {
    return <span className="tag-muted">未作答</span>
  }
  if (attempt.last_is_correct === true) {
    return <span className="tag-neon">已答对 · {attempt.attempt_count}次</span>
  }
  if (attempt.last_is_correct === false) {
    return <span className="tag-danger">曾答错 · {attempt.attempt_count}次</span>
  }
  return <span className="tag-learn">已作答 · {attempt.attempt_count}次</span>
}

/** 教材同步例题与课后作业卡片：支持题干展示、选项预览、参考解答展开及跳转实战练习。 */
export function TextbookItemCard({
  item,
  onPractice,
  showKpLink = true,
  busy = false,
}: {
  item: TextbookItem
  onPractice: (item: TextbookItem) => void
  showKpLink?: boolean
  busy?: boolean
}) {
  const { isDark } = useAppTheme()
  const [open, setOpen] = useState(false)

  const options = useMemo(() => {
    try {
      const arr = JSON.parse(item.options_json || '[]')
      return Array.isArray(arr) ? arr : []
    } catch {
      return []
    }
  }, [item.options_json])

  const isExample = item.kind === 'example'
  const showInlineCode = item.code_content.trim() && item.question_type !== '编程题'

  return (
    <div className="rounded-xl border border-ink-700/60 bg-ink-900/40 p-4 transition hover:border-ink-600/80">
      <div className="flex flex-wrap items-start justify-between gap-2">
        <div className="min-w-0 flex-1 space-y-1.5">
          <div className="flex flex-wrap items-center gap-1.5">
            <span className={isExample ? 'tag-neon' : 'tag-learn'}>
              {isExample ? '关键例题' : '课后作业'}
            </span>
            <span className="tag">{item.book_chapter}</span>
            <span className="tag">{item.question_type}</span>
            <span className="tag">{item.difficulty}</span>
            <TextbookAttemptTag attempt={item.attempt} />
            <span className="font-mono text-[11px] text-steel-500">{item.question_id}</span>
          </div>
          <h3 className="text-sm font-medium text-text-primary">{item.title}</h3>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {showKpLink && item.knowledge_point_id && (
            <Link
              to={`/learning/${item.chapter_id}/${item.knowledge_point_id}`}
              className="btn-ghost px-2.5 py-1.5 text-xs"
            >
              {isExample ? <Code2 size={13} /> : <BookOpen size={13} />}
              {isExample ? '看逐行拆解' : `${item.knowledge_point_code} ${item.knowledge_point_name}`}
            </Link>
          )}
          <button
            type="button"
            disabled={busy}
            onClick={() => onPractice(item)}
            className="btn-primary px-3 py-1.5 text-xs"
          >
            <Dumbbell size={13} /> 去题库作答
          </button>
        </div>
      </div>

      <div className="mt-3 whitespace-pre-wrap text-xs leading-6 text-steel-300">
        {item.question_content}
      </div>

      {showInlineCode && (
        <div className="mt-3">
          <Highlight theme={isDark ? themes.vsDark : themes.vsLight} code={item.code_content.trim()} language="c">
            {({ className, style, tokens, getLineProps, getTokenProps }) => (
              <pre className={`${className} code-block !text-[11px] !leading-5`} style={{ ...style, background: 'transparent' }}>
                {tokens.map((line, i) => (
                  <div key={i} {...getLineProps({ line })}>
                    <span className="mr-3 inline-block w-4 select-none text-right text-ink-600">{i + 1}</span>
                    {line.map((token, j) => <span key={j} {...getTokenProps({ token })} />)}
                  </div>
                ))}
              </pre>
            )}
          </Highlight>
        </div>
      )}

      {options.length > 0 && (
        <div className="mt-3 grid gap-1.5 sm:grid-cols-2">
          {options.map((opt: { key: string; text: string }) => (
            <div
              key={opt.key}
              className="flex items-start gap-2 rounded-lg border border-ink-700/50 bg-ink-950/40 px-3 py-2 text-xs text-steel-300"
            >
              <span className="font-mono text-steel-500">{opt.key}.</span>
              <span className="leading-5">{opt.text}</span>
            </div>
          ))}
        </div>
      )}

      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-ink-700/40 pt-3">
        <div className="flex flex-wrap items-center gap-2 text-[11px] text-steel-500">
          <span>关联知识点：{item.knowledge_point_code} · {item.knowledge_point_name}</span>
          {isExample && <span className="text-neon-dim">· 已同步至知识点逐行拆解与题库</span>}
        </div>
        <button
          type="button"
          onClick={() => setOpen((v) => !v)}
          className="inline-flex items-center gap-1 text-xs text-learn hover:underline"
        >
          <Eye size={13} />
          {open ? '收起参考解答' : '查看参考解答与解析'}
          {open ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
        </button>
      </div>

      {open && (
        <div className="mt-3 space-y-2.5 rounded-lg border border-ink-700/60 bg-ink-950/50 p-3">
          <div className="text-xs font-medium text-neon">参考答案</div>
          <AnswerText
            answer={item.correct_answer}
            type={item.question_type}
            caption={item.question_type === '编程题' ? '教材参考程序 · C11' : undefined}
          />
          {item.explanation && (
            <div className="border-t border-ink-700/50 pt-2 text-xs leading-6 text-steel-400">
              <span className="text-steel-300">解析：</span>{item.explanation}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
