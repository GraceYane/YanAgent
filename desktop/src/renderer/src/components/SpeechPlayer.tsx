import React, { useState } from 'react'
import apiClient from '../api/client'

/** 用户点击后才调用独立 TTS 接口，并以原生播放器展示返回音频。 */
export default function SpeechPlayer({ text, sessionId }: { text: string; sessionId: string }) {
  const [url, setUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  return <div className="mt-2 text-xs text-content-secondary">
    <button disabled={busy} className="border rounded px-2 py-1 cursor-pointer" onClick={async () => {
      setBusy(true); setError('')
      try {
        const result = await apiClient.voiceTts(text.slice(0, 4000), sessionId)
        if (!result.audio_url) throw new Error(result.message || '语音服务没有返回音频。')
        setUrl(apiClient.getFileUrl(result.audio_url))
      } catch (reason) { setError(String(reason)) } finally { setBusy(false) }
    }}>{busy ? '正在生成语音…' : text.length > 4000 ? '朗读前 4000 字符' : '朗读回答'}</button>
    {url && <audio src={url} controls className="mt-2 max-w-full" />}
    {error && <p role="status" className="text-danger mt-1">{error}</p>}
  </div>
}
