import React, { useEffect, useState } from 'react'
import apiClient from '../../api/client'

/** 管理联网与多模态的独立凭据；掩码提交由后端保留原密钥。 */
export default function WebSettings() {
  const [options, setOptions] = useState<Record<string, string>>({})
  const [message, setMessage] = useState('')
  useEffect(() => { apiClient.getWebOptions().then(result => setOptions(result.options)).catch(error => setMessage(String(error))) }, [])
  const change = (key: string, value: string) => setOptions(previous => ({ ...previous, [key]: value }))
  const fields = [
    ['tavily_api_key', 'Tavily API Key（选择 Tavily 时需要）', 'password'],
    ['vision_provider', '图片模型供应商（留空使用当前聊天模型）', 'text'],
    ['vision_model', '图片模型名称（须为支持图片的模型）', 'text'],
    ['audio_api_base', '语音兼容接口地址，例如 https://api.openai.com/v1', 'text'],
    ['audio_api_key', '语音接口 API Key（与聊天 Key 独立）', 'password'],
    ['asr_model', '语音识别模型，默认 whisper-1', 'text'],
    ['tts_model', '语音合成模型，默认 tts-1', 'text'],
    ['tts_voice', '合成音色，默认 alloy', 'text'],
  ]
  return <section className="rounded-xl border border-default bg-surface p-6 space-y-4">
    <h2 className="text-lg font-semibold">联网与多模态</h2>
    <p className="text-sm text-content-secondary">Bing RSS 无需 Key，可用性及实时性取决于搜索源；Tavily 可按时间检索。图片由支持视觉的模型处理，文档支持 UTF-8、PDF 文本和 DOCX 文本。语音接口需单独配置。</p>
    <label className="block">搜索来源<select className="block w-full border rounded p-2 bg-surface" value={options.search_provider || 'bing'} onChange={event => change('search_provider', event.target.value)}><option value="bing">Bing RSS（无需 Key）</option><option value="tavily">Tavily</option></select></label>
    <label className="block">浏览器<select className="block w-full border rounded p-2 bg-surface" value={options.browser_channel || (window.electronAPI?.platform === 'win32' ? 'msedge' : 'chromium')} onChange={event => change('browser_channel', event.target.value)}><option value="msedge">Microsoft Edge</option><option value="chrome">Google Chrome</option><option value="chromium">Playwright Chromium</option></select></label>
    {fields.map(([key, label, type]) => <label key={key} className="block text-sm">{label}<input className="block w-full border rounded p-2 bg-surface" type={type} autoComplete="off" value={options[key] || ''} onChange={event => change(key, event.target.value)} /></label>)}
    <button className="rounded px-4 py-2 bg-accent text-white" onClick={async () => {
      try { const result = await apiClient.saveWebOptions(options); setOptions(result.options); setMessage('已保存，后续新请求使用新配置。') } catch (error) { setMessage(String(error)) }
    }}>保存联网与多模态设置</button>
    {message && <p role="status" className="text-sm whitespace-pre-wrap">{message}</p>}
  </section>
}
