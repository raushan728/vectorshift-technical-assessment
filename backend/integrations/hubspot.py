import json
import secrets
from fastapi import Request, HTTPException, Form
from fastapi.responses import HTMLResponse
import httpx
import asyncio
import base64
import os
from dotenv import load_dotenv

load_dotenv()

from integrations.integration_item import IntegrationItem
from redis_client import add_key_value_redis, get_value_redis, delete_key_redis
CLIENT_ID = os.getenv('HUBSPOT_CLIENT_ID')
CLIENT_SECRET = os.getenv('HUBSPOT_CLIENT_SECRET')
REDIRECT_URI = 'http://localhost:8000/integrations/hubspot/oauth2callback'
AUTHORIZATION_URL = 'https://app.hubspot.com/oauth/authorize'
TOKEN_URL = 'https://api.hubapi.com/oauth/v1/token'
SCOPE = 'crm.objects.contacts.read oauth'

async def authorize_hubspot(user_id, org_id):
    state_data = {'state': secrets.token_urlsafe(32), 'user_id': user_id, 'org_id': org_id}
    encoded_state = json.dumps(state_data)
    await add_key_value_redis(f'hubspot_state:{org_id}:{user_id}', encoded_state, expire=600)
    return f'{AUTHORIZATION_URL}?client_id={CLIENT_ID}&redirect_uri={REDIRECT_URI}&scope={SCOPE}&state={encoded_state}'

async def oauth2callback_hubspot(request: Request):
    if request.query_params.get('error'):
        raise HTTPException(status_code=400, detail=request.query_params.get('error'))
    code = request.query_params.get('code')
    state = request.query_params.get('state')
    if not state: raise HTTPException(status_code=400, detail='State missing')

    # Verify State
    data = json.loads(state)
    saved_state = await get_value_redis(f'hubspot_state:{data["org_id"]}:{data["user_id"]}')
    if not saved_state: raise HTTPException(status_code=400, detail='State mismatch')

    async with httpx.AsyncClient() as client:
        response = await client.post(TOKEN_URL, data={
            'grant_type': 'authorization_code', 'code': code,
            'redirect_uri': REDIRECT_URI, 'client_id': CLIENT_ID, 'client_secret': CLIENT_SECRET
        }, headers={'Content-Type': 'application/x-www-form-urlencoded'})
        await delete_key_redis(f'hubspot_state:{data["org_id"]}:{data["user_id"]}')

    await add_key_value_redis(f'hubspot_credentials:{data["org_id"]}:{data["user_id"]}', json.dumps(response.json()), expire=600)
    return HTMLResponse('<script>window.close();</script>')

async def get_hubspot_credentials(user_id, org_id):
    creds = await get_value_redis(f'hubspot_credentials:{org_id}:{user_id}')
    if not creds: raise HTTPException(status_code=400, detail='No credentials found')
    await delete_key_redis(f'hubspot_credentials:{org_id}:{user_id}')
    return json.loads(creds)

async def get_items_hubspot(credentials):
    creds = json.loads(credentials)
    async with httpx.AsyncClient() as client:
        resp = await client.get('https://api.hubapi.com/crm/v3/objects/contacts',
                                headers={'Authorization': f'Bearer {creds.get("access_token")}'})

    items = []
    if resp.status_code == 200:
        for res in resp.json().get('results', []):
            name = f"{res['properties'].get('firstname','')} {res['properties'].get('lastname','')}".strip() or res['properties'].get('email','')
            items.append(IntegrationItem(id=res['id'], type='Contact', name=name))
    return items