/** 检查外部调试后端；只读本机健康接口，不启动或停止 Python 进程。 */
import http from 'node:http'

const rawPort = process.env.YANAGENT_EXTERNAL_BACKEND_PORT?.trim() || '9876'
if (!/^\d+$/.test(rawPort) || Number(rawPort) < 1 || Number(rawPort) > 65535) {
  console.error('[debug-desktop-check.mjs] YANAGENT_EXTERNAL_BACKEND_PORT 必须是 1～65535 的整数。')
  process.exitCode = 2
} else {
  // 与现有桌面入口统一端口字符串，避免健康检查和实际启动使用不同值。
  const port = String(Number(rawPort))
  const url = `http://127.0.0.1:${port}/api/health`
  process.exitCode = await new Promise((resolve) => {
    let settled = false
    /** 只结算一次检查结果，并回收总期限定时器。 */
    const finish = (code) => {
      if (settled) return
      settled = true
      clearTimeout(timer)
      resolve(code)
    }
    const request = http.get(url, (response) => {
      let body = ''
      response.setEncoding('utf8')
      response.on('data', (chunk) => {
        body += chunk
        if (body.length > 16384) {
          console.error('[debug-desktop-check.mjs] 健康响应过大，端口可能被其他服务占用。')
          finish(3)
          response.destroy()
          request.destroy()
        }
      })
      response.on('end', () => {
        if (settled) return
        try {
          const health = JSON.parse(body)
          if (response.statusCode === 200 && health.name === 'YanAgent' && health.status === 'ok') {
            console.log(`[debug-desktop-check.mjs] 后端已就绪：${url}`)
            finish(0)
            return
          }
        } catch {
          // 非 JSON 响应属于其他服务，不将其识别为可用的 YanAgent。
        }
        console.error(`[debug-desktop-check.mjs] ${url} 没有返回 YanAgent 健康状态，请检查端口。`)
        finish(3)
      })
      response.on('error', () => finish(1))
    })
    request.on('error', () => {
      if (!settled) console.warn(`[debug-desktop-check.mjs] 无法连接 ${url}，请确认 PyCharm 调试后端已经启动。`)
      finish(1)
    })
    const timer = setTimeout(() => {
      console.warn(`[debug-desktop-check.mjs] ${url} 在 3 秒内未响应，可能尚未启动或停在断点。`)
      finish(1)
      request.destroy()
    }, 3000)
  })
}
