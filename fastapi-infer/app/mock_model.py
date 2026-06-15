import asyncio


async def stream_mock_response(prompt: str):
    # Simulate streaming tokens; final payload is JSON string matching schema
    parts = [
        '{"npc_name":"Garrick", "dialogue":"',
        'Hello there, traveler. ',
        'The road to the east is dangerous",',
        ' "dialogue":"..."}',
    ]
    # Yield parts with small delays
    for p in parts:
        await asyncio.sleep(0.2)
        yield p
