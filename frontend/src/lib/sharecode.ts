/** 公网分享链接的 sharecode 保持工具。
 * 网关要求每个 HTTP 请求携带 ?sharecode=...（或通过带参访问获得会话 Cookie），
 * 因此前端路由跳转、整页重定向与 API 请求都必须保留该参数，避免裸路径返回「链接不完整」。
 */
const STORAGE_KEY = 'clo_sharecode'

export function getShareCode(): string {
  const fromUrl = new URLSearchParams(window.location.search).get('sharecode')
  if (fromUrl) {
    try { sessionStorage.setItem(STORAGE_KEY, fromUrl) } catch { /* 隐私模式忽略 */ }
    return fromUrl
  }
  try { return sessionStorage.getItem(STORAGE_KEY) || '' } catch { return '' }
}

export function withShareCode(url: string): string {
  const code = getShareCode()
  if (!code) return url
  // 只处理站内相对路径或同源完整 URL
  const isRelative = url.startsWith('/') || url.startsWith('./') || url.startsWith('?')
  let parsed: URL
  try {
    parsed = new URL(url, window.location.origin)
  } catch {
    return url
  }
  if (parsed.origin !== window.location.origin) return url
  if (parsed.searchParams.has('sharecode')) return url
  parsed.searchParams.set('sharecode', code)
  if (isRelative) return parsed.pathname + parsed.search + parsed.hash
  return parsed.toString()
}

/** 启动时记住 sharecode，并让 React Router 的每次 pushState/replaceState 自动带上它。 */
export function installShareCodeGuard(): void {
  const code = getShareCode()
  if (!code) return

  const current = new URL(window.location.href)
  if (!current.searchParams.has('sharecode')) {
    current.searchParams.set('sharecode', code)
    window.location.replace(current.toString())
    return
  }

  const patch = (method: 'pushState' | 'replaceState') => {
    const original = window.history[method].bind(window.history)
    window.history[method] = ((state: unknown, title: string, url?: string | URL | null) => {
      const next = typeof url === 'string' ? withShareCode(url) : url
      return original(state, title, next as string | URL | null)
    }) as History[typeof method]
  }
  patch('pushState')
  patch('replaceState')
}
