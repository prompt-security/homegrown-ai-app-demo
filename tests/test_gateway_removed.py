"""Gateway mode was removed: legacy inputs are accepted and ignored, chat always uses API scanning."""

import json
import os
import pytest
from unittest.mock import AsyncMock, patch

from auth import create_access_token, hash_password
from crypto import encrypt
from models import User
from prompt_security import PromptSecurityResult


@pytest.fixture(autouse=True)
def _chdir_to_app():
    original = os.getcwd()
    os.chdir(os.path.join(os.path.dirname(__file__), "..", "app"))
    yield
    os.chdir(original)


def _bearer(user_id: int) -> dict:
    return {"Authorization": f"Bearer {create_access_token({'sub': str(user_id)})}"}


def _ps_pass() -> PromptSecurityResult:
    return PromptSecurityResult(allowed=True, action="pass", modified_text=None, violations=[], raw={}, raw_request={})


def _fake_stream():
    class _Chunk:
        usage = None

        class _Choice:
            class _Delta:
                content = "hello"

            delta = _Delta()

        choices = [_Choice()]

    async def _gen():
        yield _Chunk()

    return _gen()


def _events(raw: str) -> list[dict]:
    out = []
    for block in raw.strip().split("\n\n"):
        for part in block.split("\n"):
            if part.startswith("data: "):
                out.append(json.loads(part[6:]))
    return out


async def _make_admin(db) -> User:
    admin = User(email="admin-gw@test.com", hashed_password=hash_password("password"), role="admin", is_active=True)
    db.add(admin)
    await db.commit()
    await db.refresh(admin)
    return admin


def test_schemas_no_longer_expose_gateway_fields():
    from schemas import PSConfigUpdate, PSTenantCreate, PSTenantOut, PSTenantUpdate, UserOut

    for schema in (PSTenantCreate, PSTenantUpdate, PSTenantOut):
        assert "gateway_url" not in schema.model_json_schema()["properties"]
    assert "ps_mode" not in UserOut.model_json_schema()["properties"]
    assert "ps_mode" not in PSConfigUpdate.model_json_schema()["properties"]


@pytest.mark.asyncio
async def test_ps_config_ignores_legacy_gateway_mode(client, db, test_user, test_tenant):
    test_user.ps_mode = "gateway"
    await db.commit()

    response = await client.patch(
        "/users/me/ps-config",
        headers=_bearer(test_user.id),
        json={"ps_tenant_id": test_tenant.id, "ps_mode": "gateway", "ps_enabled": True},
    )

    assert response.status_code == 200
    assert "ps_mode" not in response.json()
    await db.refresh(test_user)
    assert test_user.ps_mode == "api"


@pytest.mark.asyncio
async def test_tenant_create_and_patch_ignore_gateway_url(client, db):
    admin = await _make_admin(db)

    created = await client.post(
        "/admin/ps-tenants",
        headers=_bearer(admin.id),
        json={"name": "legacy", "base_url": "https://legacy.prompt.security", "gateway_url": "https://legacy.prompt.security/v1"},
    )
    assert created.status_code == 201
    body = created.json()
    assert "gateway_url" not in body

    patched = await client.patch(
        f"/admin/ps-tenants/{body['id']}",
        headers=_bearer(admin.id),
        json={"gateway_url": "https://other.prompt.security/v1"},
    )
    assert patched.status_code == 200
    assert "gateway_url" not in patched.json()

    listed = await client.get("/admin/ps-tenants", headers=_bearer(admin.id))
    assert all("gateway_url" not in t for t in listed.json())


@pytest.mark.asyncio
async def test_legacy_gateway_user_gets_api_scanning(client, db, test_user, test_tenant):
    test_user.ps_tenant_id = test_tenant.id
    test_user.ps_api_key_enc = encrypt("test-app-id")
    test_user.ps_enabled = True
    test_user.ps_mode = "gateway"
    await db.commit()

    llm = AsyncMock()
    llm.chat.completions.create = AsyncMock(return_value=_fake_stream())

    with (
        patch("main._user_llm_client", return_value=(llm, "gpt-4o-mini")),
        patch("main.PromptSecurityClient.protect_prompt", new=AsyncMock(return_value=_ps_pass())) as mock_prompt,
        patch("main.PromptSecurityClient.protect_response", new=AsyncMock(return_value=_ps_pass())) as mock_response,
    ):
        response = await client.post(
            "/chat/stream",
            headers=_bearer(test_user.id),
            json={"messages": [{"role": "user", "content": "hi"}], "model": "gpt-4o-mini"},
        )

    assert response.status_code == 200
    done = next(e for e in _events(response.text) if e.get("type") == "done")
    assert done["ps_scanned"] is True
    assert done["ps_action"] != "gateway"
    assert mock_prompt.await_count == 1
    assert mock_response.await_count == 1


@pytest.mark.asyncio
async def test_guest_chat_with_legacy_gateway_config_uses_api_scanning(client):
    llm = AsyncMock()
    llm.chat.completions.create = AsyncMock(return_value=_fake_stream())

    with (
        patch("main._guest_llm_client", return_value=(llm, "gpt-4o-mini")),
        patch("main.PromptSecurityClient.protect_prompt", new=AsyncMock(return_value=_ps_pass())) as mock_prompt,
        patch("main.PromptSecurityClient.protect_response", new=AsyncMock(return_value=_ps_pass())) as mock_response,
    ):
        response = await client.post(
            "/guest/chat/stream",
            json={
                "messages": [{"role": "user", "content": "hi"}],
                "model": "gpt-4o-mini",
                "ps_config": {
                    "base_url": "https://test.prompt.security",
                    "gateway_url": "https://test.prompt.security/v1",
                    "app_id": "test-app-id",
                    "mode": "gateway",
                    "enabled": True,
                },
            },
        )

    assert response.status_code == 200
    done = next(e for e in _events(response.text) if e.get("type") == "done")
    assert done["ps_action"] != "gateway"
    assert mock_prompt.await_count == 1
    assert mock_response.await_count == 1
