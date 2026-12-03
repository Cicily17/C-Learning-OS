import { useCallback, useEffect, useState } from 'react'
import { Clock3, Target, ListOrdered, Trophy, RefreshCw, Crown, Medal, Radio } from 'lucide-react'
import { Heading } from '@astryxdesign/core/Heading'
import { Text } from '@astryxdesign/core/Text'
import { Button } from '@astryxdesign/core/Button'
import { leaderboardApi } from '../api/client'
import { MascotMark } from '../components/Brand'
import { useToast } from '../components/Layout'

type RankType = 'duration' | 'accuracy' | 'count'
type Row = {
  user_id: string
  name: string
  school: string
  major: string
  level: number
  value: number
  rank: number
  is_me: boolean
  duration_minutes: number
  answered: number
  accuracy: number
}

const TYPES: { key: RankType; label: string; en: string; icon: typeof Clock3; desc: string }[] = [
  { key: 'duration', label: '最长练习时间', en: 'STUDY TIME', icon: Clock3, desc: '学习记录 + 练习 + 考试的累计时长' },
  { key: 'accuracy', label: '正确率最高', en: 'ACCURACY', icon: Target, desc: '至少答满 5 题才参与排名，避免偶然满分' },
  { key: 'count', label: '刷题最多', en: 'VOLUME', icon: ListOrdered, desc: '练习与考试中实际作答的题目总数' },
]

function medal(rank: number) {
  if (rank === 1) return <Crown size={17} className="text-challenge" />
  if (rank === 2) return <Medal size={16} className="text-steel-300" />
  if (rank === 3) return <Medal size={16} className="text-challenge-dim" />
  return <span className="font-mono text-xs text-steel-500">{String(rank).padStart(2, '0')}</span>
}

export default function Leaderboard() {
  const toast = useToast()
  const [type, setType] = useState<RankType>('duration')
  const [data, setData] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  const load = useCallback(() => {
    setLoading(true)
    leaderboardApi.list(type, 10)
      .then((r) => setData(r.data))
      .catch((e: Error) => toast(e.message, 'error'))
      .finally(() => setLoading(false))
  }, [type, toast])

  useEffect(() => { load() }, [load])

  const rows: Row[] = data?.items || []
  const me: Row | null = data?.me || null
  const max = Math.max(1, ...rows.map((r) => r.value))
  const current = TYPES.find((t) => t.key === type)!

  const valueText = (r: Row) => {
    if (type === 'duration') return `${r.value} 分钟`
    if (type === 'accuracy') return `${r.value.toFixed(1)}%`
    return `${r.value} 题`
  }

  return (
    <div className="space-y-5">
      <section className="panel zsb-hero flex flex-wrap items-center justify-between gap-5 p-6">
        <div className="flex items-start gap-4">
          <MascotMark size={58} />
          <div>
            <div className="eyebrow mb-2">NETWORK LEADERBOARD · 联网排行榜</div>
            <Heading level={2}>编译猫学习榜</Heading>
            <Text type="supporting">数据来自全站真实学习、练习与考试记录，完成一次练习后自动上榜。</Text>
          </div>
        </div>
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1.5 rounded-lg border border-neon/25 bg-neon/[0.07] px-2.5 py-1.5 text-xs text-neon">
            <Radio size={13} className="animate-pulse-soft" /> LIVE
          </div>
          <Button label="刷新榜单" variant="ghost" size="sm" icon={<RefreshCw size={14} />}
            onClick={load} isLoading={loading} />
        </div>
      </section>

      <div className="flex flex-wrap gap-2">
        {TYPES.map((t) => {
          const Icon = t.icon
          return (
            <button key={t.key}
              className={`inline-flex items-center gap-2 whitespace-nowrap rounded-xl border px-4 py-2.5 text-sm transition ${
                type === t.key ? 'border-neon/50 bg-neon/10 text-neon'
                  : 'border-ink-700/70 bg-ink-900/50 text-steel-400 hover:text-text-primary'
              }`}
              onClick={() => setType(t.key)}>
              <Icon size={16} /> {t.label}
            </button>
          )
        })}
      </div>

      <section className="panel p-5 sm:p-6">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <Trophy size={17} className="text-challenge" />
              <Heading level={3}>{current.label}</Heading>
              <span className="font-mono text-[11px] tracking-[0.16em] text-steel-600">{current.en}</span>
            </div>
            <Text type="supporting">{current.desc}</Text>
          </div>
          <div className="text-right text-xs text-steel-500">
            <div>参与者 <span className="font-mono text-text-primary">{data?.total_participants ?? 0}</span> 人</div>
            <div className="mt-1">更新于 {data?.updated_at?.replace('T', ' ') || '—'}</div>
          </div>
        </div>

        {loading && <div className="py-14 text-center text-sm text-steel-500">正在连接学习数据…</div>}

        {!loading && rows.length === 0 && (
          <div className="flex flex-col items-center gap-3 py-12 text-center">
            <MascotMark size={62} />
            <div className="text-sm text-text-primary">榜单还是空的，编译猫正在等你开跑</div>
            <Text type="supporting">完成任意一次练习或考试，就会带着真实成绩出现在这里。</Text>
          </div>
        )}

        {!loading && rows.length > 0 && (
          <div className="grid gap-4 lg:grid-cols-[minmax(0,1fr)_300px]">
            <div className="overflow-hidden rounded-xl border" style={{ borderColor: 'var(--panel-line)' }}>
              {rows.map((r) => (
                <div key={r.user_id} className="rank-row" data-me={r.is_me}>
                  <div className="flex items-center gap-2">
                    <span className="rank-no" data-top={r.rank <= 3}>{medal(r.rank)}</span>
                  </div>
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-baseline gap-2">
                      <span className="truncate text-sm font-semibold text-text-primary">{r.name}</span>
                      <span className="truncate text-xs text-steel-500">{r.school || '—'} · Lv.{r.level}</span>
                      {r.is_me && <span className="tag-neon">我</span>}
                    </div>
                    <div className="mt-2 h-1 w-full max-w-[420px] overflow-hidden rounded-full bg-ink-800/70">
                      <div className="rank-bar" style={{ width: `${Math.max(3, r.value / max * 100)}%` }} />
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="font-mono text-sm font-bold text-text-primary">{valueText(r)}</div>
                    <div className="mt-1 text-[11px] text-steel-500">
                      {type === 'duration' ? `${r.answered} 题 · ${r.accuracy.toFixed(0)}% 正确`
                        : type === 'accuracy' ? `${r.answered} 题作答`
                          : `${r.duration_minutes} 分钟 · ${r.accuracy.toFixed(0)}% 正确`}
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <aside className="space-y-3">
              <div className="rounded-xl border p-5" style={{
                borderColor: 'rgb(var(--c-neon) / 0.35)', background: 'rgb(var(--c-neon) / 0.08)',
              }}>
                <div className="eyebrow mb-3">MY RANKING · 我的排名</div>
                {me ? (
                  <>
                    <div className="flex items-end gap-2">
                      <span className="display-num text-neon">#{me.rank}</span>
                      <span className="mb-2 text-sm font-semibold text-text-primary">{valueText(me)}</span>
                    </div>
                    <Text type="supporting">{me.name} · {me.school || '未填写学校'}</Text>
                  </>
                ) : (
                  <>
                    <div className="mb-2 text-2xl font-bold text-text-primary">暂未上榜</div>
                    <Text type="supporting">这一项还没有数据，先去做一组练习吧。</Text>
                  </>
                )}
              </div>
              <div className="rounded-xl border p-5" style={{
                borderColor: 'var(--panel-line)', background: 'rgb(var(--c-ink-800) / 0.30)',
              }}>
                <div className="eyebrow mb-3">RULES · 规则</div>
                <ul className="space-y-2 text-xs leading-5 text-steel-400">
                  <li>· 时长 = 知识点学习 + 练习用时 + 考试用时</li>
                  <li>· 正确率榜至少答满 {data?.min_attempts ?? 5} 题</li>
                  <li>· 排行榜只统计启用中的账号</li>
                  <li>· 每次请求都从数据库实时聚合</li>
                </ul>
              </div>
            </aside>
          </div>
        )}
      </section>
    </div>
  )
}
