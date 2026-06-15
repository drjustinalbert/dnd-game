const express = require('express');
const app = express();

app.use(express.json());

const FASTAPI_URL = process.env.FASTAPI_URL || 'http://localhost:8001/infer';
const PORT = process.env.PORT || 3000;

app.get('/health', (req, res) => res.json({ ok: true }));

app.post('/api/infer', async (req, res) => {
  const apiKey = req.headers['x-api-key'];
  if (!apiKey) return res.status(401).json({ error: 'missing x-api-key header' });

  try {
    const upstream = await fetch(FASTAPI_URL, {
      method: 'POST',
      headers: {
        'content-type': 'application/json',
        'x-api-key': apiKey,
      },
      body: JSON.stringify(req.body),
    });

    res.status(upstream.status);
    // copy headers
    upstream.headers.forEach((v, k) => res.setHeader(k, v));

    // stream body to client
    const reader = upstream.body.getReader();
    const decoder = new TextDecoder();
    res.flushHeaders();
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      res.write(decoder.decode(value));
    }
    res.end();
  } catch (err) {
    console.error('proxy error', err);
    res.status(500).json({ error: 'upstream error' });
  }
});

app.listen(PORT, () => console.log(`Express gateway listening on ${PORT}`));
