import React, { useState } from 'react'

export default function App() {
  const [out, setOut] = useState('')

  async function callInfer() {
    setOut('')
    const res = await fetch('http://localhost:3000/api/infer', {
      method: 'POST',
      headers: { 'content-type': 'application/json', 'x-api-key': 'dev-key' },
      body: JSON.stringify({ prompt: 'Describe a friendly NPC' }),
    })
    if (!res.ok) {
      setOut('error')
      return
    }
    const reader = res.body.getReader()
    const decoder = new TextDecoder()
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      setOut((s) => s + decoder.decode(value))
    }
  }

  return (
    <div style={{ padding: 20 }}>
      <h1>dnd-game Starter</h1>
      <button onClick={callInfer}>Call Inference</button>
      <pre style={{ whiteSpace: 'pre-wrap', marginTop: 12 }}>{out}</pre>
    </div>
  )
}
