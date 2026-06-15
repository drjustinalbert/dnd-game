from fastapi import FastAPI, Request, Header, HTTPException
from fastapi.responses import StreamingResponse
from .schemas import InferenceRequest, InferenceResponse
from .mock_model import stream_mock_response
import os
import httpx
from .db import init_db
import json

app = FastAPI()


@app.on_event('startup')
def on_startup():
    # initialize DB tables (creates sqlite file by default or connects to Postgres when configured)
    init_db()


@app.get('/health')
async def health():
    return {'ok': True}


@app.post('/infer')
async def infer(request: Request, x_api_key: str = Header(None)):
    if not x_api_key:
        raise HTTPException(status_code=401, detail='missing x-api-key')

    body = await request.json()
    try:
        req = InferenceRequest(**body)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    async def event_stream():
        # Prefer forwarding to an external AI server if configured (compatible with OpenAI-style chat completions)
        ai_url = os.environ.get('AI_SERVER_URL')
        ai_model = os.environ.get('AI_MODEL')
        ai_key = os.environ.get('AI_API_KEY')

        if not ai_url:
            # fallback to mock model streaming
            assembled = ''
            async for chunk in stream_mock_response(req.prompt):
                assembled += chunk
                yield f"data: {chunk}\n\n"
            try:
                parsed = json.loads(assembled)
                resp = InferenceResponse(**parsed)
                yield f"event: done\ndata: {resp.json()}\n\n"
            except Exception:
                yield f"event: error\ndata: invalid-response\n\n"
            return

        # Build OpenAI-compatible payload
        payload = {
            'model': ai_model,
            'messages': [
                {'role': 'user', 'content': req.prompt}
            ]
        }

        headers = {'Content-Type': 'application/json'}
        if ai_key:
            headers['Authorization'] = f'Bearer {ai_key}'

        # POST to {AI_SERVER_URL}/v1/chat/completions and stream back any text/event-stream or chunked responses
        target = f"{ai_url.rstrip('/')}/v1/chat/completions"
        timeout = int(os.environ.get('AI_FETCH_TIMEOUT_MS') or 60000) / 1000.0

        async with httpx.AsyncClient(timeout=timeout) as client:
            try:
                # request streaming response if supported
                async with client.stream('POST', target, json=payload, headers=headers) as resp:
                    # if provider returns non-200, capture body and return error
                    if resp.status_code >= 400:
                        body = await resp.aread()
                        yield f"event: error\ndata: {resp.status_code} {body.decode(errors='replace')}\n\n"
                        return

                    # stream raw chunks back as SSE data events
                    async for chunk in resp.aiter_bytes():
                        if not chunk:
                            continue
                        text = chunk.decode(errors='ignore')
                        # forward chunk as data event
                        yield f"data: {text.replace('\n', '\\n')}\n\n"

                    # signal done
                    yield f"event: done\ndata: {{}}\n\n"
            except httpx.RequestError as e:
                yield f"event: error\ndata: request-failed: {str(e)}\n\n"
                return

    return StreamingResponse(event_stream(), media_type='text/event-stream')
