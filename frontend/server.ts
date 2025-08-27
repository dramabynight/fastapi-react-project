/*
Serverless cold start and wake-up behavior (documentation only)

Context
- This frontend SSR service calls a serverless FastAPI backend on Railway using private networking.
- When idle for a few minutes (~5m typical), the backend scales to zero. The first request that arrives will cold-start the backend and can take several seconds (often 3–8s, sometimes longer under load).
- Subsequent requests are fast until the backend idles again.

Current implementation (no functional change in this file)
- If INTERNAL_API_URL is set, we make a lightweight wake-up GET to '/'.
- We then wait 3 seconds and perform an authenticated GET to '/api/v1/health' with the 'x-internal-key' header when available.
- The health request currently has a 1.5s timeout. If it times out or fails, we label the backend as 'unreachable' in the SSR Hello World output.

What this means for normal API calls
- A dedicated wake-up call is not strictly required: any normal API call will also wake the serverless backend. It may simply take longer on the first call.
- The 'unreachable' label can be a false negative during cold starts if our timeout is too aggressive. The backend would become reachable if we waited/retried a bit longer.

Roadmap to strengthen wake-up logic (design notes; not implemented here)
1) Replace fixed 3s wait + single attempt with a short retry/backoff window (e.g., 4 attempts over ~10–15s total).
2) Increase request timeout for the health/API probe to ~3–5s to better accommodate cold starts.
3) Cache success in-memory for ~5 minutes (TTL) so subsequent requests skip probing while the backend is warm.
4) Coalesce concurrent probes with a single inflight promise to avoid stampedes on cold start.
5) Optionally remove the separate '/' warm call and rely solely on '/api/v1/health' with retries/backoff.
6) Optional keep-warm: after a successful probe, ping every ~4 minutes for a short session window (10–15m) to maintain responsiveness during active use.
7) Improve logging and cleanup: log full errors (not only error.message) and clear timeouts in finally blocks.

Optional environment toggles (for future implementation)
- WAKEUP_ENABLED=true|false
- WAKEUP_MAX_WAIT_MS=15000
- WAKEUP_RETRY_DELAYS_MS=500,1000,2000,4000
- WAKEUP_HEALTH_TTL_MS=300000

Security notes
- Never expose INTERNAL_API_URL to the browser; keep server-to-server only.
- Send 'x-internal-key' matching backend INTERNAL_API_KEY; backend routes under '/api/v1' enforce this via dependency guards.

Related docs: deployments/railway/README.md (networking and troubleshooting), backend/docs/SECURITY.md
*/
import React from 'react'
import { renderToString } from 'react-dom/server'

const INTERNAL_API_URL = process.env.INTERNAL_API_URL || ''
const INTERNAL_API_KEY = process.env.INTERNAL_API_KEY || ''

function App({ backendStatus }: { backendStatus: string }): React.ReactElement {
  return React.createElement(
    'div',
    { style: { fontFamily: 'system-ui, -apple-system, Segoe UI, Roboto, sans-serif' } },
    React.createElement('h1', null, 'Hello World (SSR)'),
    React.createElement('p', null, 'This page is rendered on the server.'),
    React.createElement('p', { style: { color: '#64748b' } }, `Backend: ${backendStatus}`)
  )
}

const PORT = Number(process.env.PORT || 3000)

function renderHtml(body: string): string {
  return `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Hello World (SSR)</title>
  </head>
  <body>
    <div id="root">${body}</div>
  </body>
</html>`
}

Bun.serve({
  // Bind to IPv6 to ensure compatibility with Railway private networking (IPv6-only)
  hostname: '::',
  port: PORT,
  fetch: async (req) => {
    const { pathname } = new URL(req.url)
    if (pathname === '/' || pathname === '/index.html') {
      let backendStatus = 'not-configured'
      if (INTERNAL_API_URL) {
        // DEBUG: Log environment variables and API call
        console.log('🔍 DEBUG: Attempting to reach backend')
        console.log('🔍 DEBUG: INTERNAL_API_URL =', INTERNAL_API_URL)
        console.log('🔍 DEBUG: INTERNAL_API_KEY present =', !!INTERNAL_API_KEY)

        try {
          // Wake-up call for serverless backend
          console.log('🔍 DEBUG: Sending wake-up call to backend')
          const wakeUpUrl = `${INTERNAL_API_URL.replace(/\/$/, '')}/`
          await fetch(wakeUpUrl, { headers: { 'User-Agent': 'Wake-Up-Call' } })
          console.log('🔍 DEBUG: Wake-up call sent, waiting 5 seconds...')
          await new Promise(resolve => setTimeout(resolve, 5000)) // Wait for backend to wake up

          const c = new AbortController()
          const timeout = setTimeout(() => c.abort(), 1500)
          const healthUrl = `${INTERNAL_API_URL.replace(/\/$/, '')}/api/v1/health`
          console.log('🔍 DEBUG: Calling URL =', healthUrl)

          const headers: Record<string, string> = { Accept: 'application/json' }
          if (INTERNAL_API_KEY) headers['x-internal-key'] = INTERNAL_API_KEY
          console.log('🔍 DEBUG: Headers =', JSON.stringify(headers))

          const res = await fetch(healthUrl, { signal: c.signal, headers })
          console.log('🔍 DEBUG: Response status =', res.status)
          console.log('🔍 DEBUG: Response headers =', Object.fromEntries(res.headers.entries()))

          clearTimeout(timeout)
          if (res.ok) {
            const data = await res.json().catch(() => ({} as any))
            console.log('🔍 DEBUG: Response data =', data)
            backendStatus = typeof data?.status === 'string' ? data.status : `ok:${res.status}`
          } else {
            const errorText = await res.text().catch(() => 'Unable to read error')
            console.log('🔍 DEBUG: Error response =', errorText)
            backendStatus = `http-${res.status}`
          }
        } catch (error) {
          const err = error as unknown
          console.log('🔍 DEBUG: Connection error =', err)
          backendStatus = 'unreachable'
        }
      } else {
        console.log('🔍 DEBUG: INTERNAL_API_URL is not set!')
      }
      const body = renderToString(React.createElement(App, { backendStatus }))
      return new Response(renderHtml(body), {
        headers: { 'Content-Type': 'text/html; charset=utf-8' },
      })
    }
    return new Response('Not Found', { status: 404 })
  },
})

console.log(`[frontend-ssr] listening on http://0.0.0.0:${PORT}`)
