# HomeGrown App Demo

A multi-user AI chat application with deep [Prompt Security](https://www.prompt.security) integration, built with FastAPI, PostgreSQL, and LiteLLM. With a lot of blood sweat and tears. 

---

## Features

### Core Chat
- **Multi-user streaming chat** — real-time SSE responses with full session history
- **Per-user daily message limits** — configurable caps to control usage
- **Multiple LLM providers** — OpenAI, Anthropic, Google, Perplexity, and OpenRouter (including free models) via LiteLLM

### Prompt Security Integration
- **Prompt Security API scanning** — explicit prompt and response scanning (`POST /api/protect`) before and after each LLM call; violations shown as clickable detail cards with full PS response JSON
- **PS API inspector** — collapsible panel beneath each violation card shows raw PS request/response JSON, syntax-highlighted
- **File sanitization** — dedicated **🛡️ File Scan** button in the toolbar opens a full-width modal; drag-and-drop or load a built-in example file (PII test PDF) and submit it through the PS `/api/sanitizeFile` two-step async API; results show an action badge, per-category finding chips (e.g. Sensitive Data, Language Detector), and a detailed entity table with type, original value, confidence score, and redacted token for each finding

### Demo & Education
- **Interactive walkthrough** — step-by-step tour showing the exact Python code running at each stage: user input → PS prompt scan → LLM call → PS response scan → display
- **Side-by-side compare mode** — splits the chat into two live columns: left with PS active, right with raw LLM output, so the impact of PS is immediately visible
- **Pre-built demo scenarios** — ready-to-load prompts for PII detection, topic policy, token DoS, and prompt injection, each with Load and Compare buttons
- **API Flow diagram** — animated architecture-style diagram (Intro → API Flow) showing User → App → Prompt Security scan → LLM → Prompt Security scan → User, with hover tooltips
- **Integration Guide** — copy-ready Prompt Security API examples (cURL / Python / Node.js) for prompt and response protection, the full prevention flow, policies and metadata fields, file sanitization, the response format, and no-code tools, plus LiteLLM / Portkey / NeMo plugin snippets

### Admin & Audit
- **Admin dashboard** — message volume charts, model distribution, PS action breakdown, top users, per-user detail views
- **User management** — create, edit, and delete users; set per-user daily message limits and model restrictions
- **PS tenant management** — create and manage multiple Prompt Security tenants with separate App IDs and URLs
- **Audit log** — all config changes (PS settings, user/tenant CRUD) appear in the activity log alongside chat messages

---

## Quick Start

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) and Docker Compose

### IMPORTANT — Upgrading from a previous version?

Due to backend changes, remove old containers, volumes, and images before starting fresh:

```bash
docker compose down -v --rmi all
```

This stops all containers, deletes the named volumes (database, app data, Ollama models), and removes locally-built images. Your `docker-compose.yml` and config files are not touched.

> **Note:** This will erase all chat history, users, and settings stored in the database. Export anything you need first.


### 1. Clone the repo

```bash
git clone https://github.com/prompt-security/homegrown-ai-app-demo.git
cd homegrown-ai-app-demo
```

### 2. Build and Start all services

```bash
docker compose up -d --build
```

> **Note:** On first run, LiteLLM applies ~110 database migrations. This takes 3–5 minutes. Subsequent starts are instant. Check progress with:
>
> ```bash
> docker compose logs -f
> ```

### 3. Complete initial setup

Open [http://localhost:9100/admin](http://localhost:9100/admin). On first run the admin panel opens directly on the **Settings** page. Work through each section — Security (encryption key, JWT secret, admin password), then any other sections flagged with a red dot — until the nav is clear.

### 4. Open Mode vs User Mode

The app supports two ways to use the chat interface:

| | Open Mode (Guest) | User Mode |
| --- | --- | --- |
| **Login required** | No | Yes |
| **Who uses it** | Walk-up visitors, demo audiences | Named accounts created by admin |
| **Identity** | Optional name + email (or anonymous by IP) | Email + password |
| **PS config** | Supplied per-request in the UI | Saved in user profile |
| **Session history** | Stored by guest ID for that session | Persistent across sessions |
| **Activity logging** | Logged in admin as guest events | Logged in admin under user account |
| **Daily limits** | Not enforced | Enforced per-user if set |

**Open Mode** is ideal for demos and live events, or a hosted instance of this application — visitors can start chatting immediately without creating an account. Prompt Security can still be configured and tested in real time.

**User Mode** is for recurring users who need persistent history, saved PS settings, and usage tracking. Admin creates accounts from the dashboard. This is ideal for local installations that isn't hosted.

Both modes can be active simultaneously — the chat UI shows a identification option while still allowing guest access.

### 5. Available URLs

| URL | Description |
| --- | ----------- |
| [http://localhost:9100](http://localhost:9100) | Chat UI |
| [http://localhost:9100/admin](http://localhost:9100/admin) | Admin dashboard (requires password) |
| [http://localhost:4000](http://localhost:4000) | LiteLLM proxy (direct) |

---

## LLM Providers & Models

The app supports two routing paths for LLM calls:

### LiteLLM (proxy)

A LiteLLM proxy runs as a separate Docker service on port 4000. Models listed in `litellm/config.yaml` are served through it. The following are enabled by default:

| Model | Provider | Notes |
| ----- | -------- | ----- |
| `gpt-4o` / `gpt-4o-mini` / `gpt-5-nano` | OpenAI | Requires `OPENAI_API_KEY` |
| `claude-sonnet-4-5-20250929` | Anthropic | Requires `ANTHROPIC_API_KEY` |
| `sonar` | Perplexity | Requires `PERPLEXITY_API_KEY` |
| `gemini-2.0-flash` / `gemini-1.5-pro` | Google via OpenRouter | Requires `OPENROUTER_API_KEY` |
| `meta-llama/llama-3.3-70b-instruct:free` | OpenRouter | **Free** |
| `meta-llama/llama-3.1-8b-instruct:free` | OpenRouter | **Free** |
| `deepseek/deepseek-r1:free` | OpenRouter | **Free** |
| `qwen/qwen-2.5-72b-instruct:free` | OpenRouter | **Free** |
| `qwen/qwen3-next-80b-a3b-instruct:free` | OpenRouter | **Free** |
| `qwen/qwen3-coder:free` | OpenRouter | **Free** |
| `mistralai/mistral-7b-instruct:free` | OpenRouter | **Free** |
| `microsoft/phi-3-mini-128k-instruct:free` | OpenRouter | **Free** |
| `nvidia/nemotron-nano-9b-v2:free` | OpenRouter | **Free** |
| `nvidia/nemotron-3-super-120b-a12b:free` | OpenRouter | **Free** |
| `minimax/minimax-m2.5:free` | OpenRouter | **Free** |
| `stepfun/step-3.5-flash:free` | OpenRouter | **Free** |
| `liquid/lfm-2.5-1.2b-thinking:free` | OpenRouter | **Free** |
| `nousresearch/hermes-3-llama-3.1-405b:free` | OpenRouter | **Free** |
| `bytedance/seedance-1-5-pro` | OpenRouter | Requires `OPENROUTER_API_KEY` |
| `sourceful/riverflow-v2-fast-preview` | OpenRouter | Requires `OPENROUTER_API_KEY` |
| `ollama/*` | Ollama (local) | See [Ollama](#ollama-local-models) |
| `huggingface/Qwen3VL-8B-Instruct-F16` | Local OpenAI-compatible | See [Local endpoint](#local-openai-compatible-endpoint) |

### LiteLLM master key

By default the LiteLLM proxy runs without authentication — it accepts any request, including direct calls to port 4000. This is fine for local installs where the port is not exposed externally.

> **Note:** The LiteLLM UI at `http://localhost:4000/ui` requires a master key to log in. Without one set, you cannot access the UI.

To enable the UI and lock down the proxy, set the key in **both** places — they must match:

1. `litellm/config.yaml` — tells LiteLLM to require the key:
   ```yaml
   general_settings:
     master_key: sk-your-secret-key
   ```
2. `docker-compose.yml` (or `.env`) — tells the app what key to send:
   ```yaml
   LITELLM_MASTER_KEY: sk-your-secret-key
   ```

Setting only one of the two will either break the app (key required but app sends none) or do nothing useful (app sends a key but proxy ignores it).

To add or remove models, edit `litellm/config.yaml` and restart the `litellm` service:

```bash
docker compose restart litellm
```

### Direct provider routing (model discovery)

When an API key is saved for a supported provider in **Admin → Settings → LLM API Keys**, the app queries that provider's `/models` endpoint and populates the model picker with all available models — no changes to `litellm/config.yaml` needed.

Discovered models use a `provider/model-id` prefix (e.g. `openai/gpt-4.1`, `anthropic/claude-opus-4`) and are called **directly** against the provider's API, bypassing LiteLLM entirely. This means:

- Any model the provider exposes is instantly available in the UI after saving a key
- The LiteLLM proxy is not involved in these calls
- Per-user API keys take priority over the shared admin key for that provider

| Provider | Env var / admin key | Discovery source |
| -------- | ------------------- | ---------------- |
| OpenAI | `OPENAI_API_KEY` | `GET /v1/models` (filtered to chat models) |
| Anthropic | `ANTHROPIC_API_KEY` | `GET /v1/models` (falls back to a static known-model list) |
| Google | `GOOGLE_API_KEY` | `GET /v1beta/openai/models` |
| Perplexity | `PERPLEXITY_API_KEY` | `GET /v1/models` |
| OpenRouter | `OPENROUTER_API_KEY` | `GET /v1/models` |

Discovered models are persisted in the database and survive restarts. Re-triggering discovery (by re-saving a key in the admin panel) refreshes the list.

---

## Prompt Security

### Setup

1. Log in as admin and go to **Settings → PS Regions**.
2. Create a region with your PS `base_url`. It must be a public HTTPS hostname — localhost, `.local`, private IPs, and reserved networks are rejected.
3. In **Settings → Security**, select the region and enter your PS App ID.

### How scanning works

The app calls the Prompt Security API (`POST /api/protect`) explicitly before and after each LLM call. Violations are shown as clickable detail cards.

> Gateway mode was removed on 2026-12-21. Existing users and open-mode browsers that were set to Gateway mode fall back to API scanning automatically; the `ps_tenants.gateway_url` and `users.ps_mode` columns are kept but no longer used, and will be dropped in a later release.

> **Important:** Each PS tenant has its own App ID. If you switch tenants, you must re-enter the App ID for the new tenant. The previous App ID is automatically cleared on tenant change.

---

## Ollama (local models)

Ollama lets you run open-weight models locally — no cloud API key needed.

### Prerequisites

**Hardware:**
- **Apple Silicon (M1/M2/M3/M4):** Works out of the box via Metal. 8 GB RAM minimum; 16 GB+ recommended for 7B+ models.
- **NVIDIA GPU:** Requires [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/install-guide.html) installed on the host. The Ollama container will use the GPU automatically.
- **CPU only:** Works but is slow. Stick to small models (1B–3B).

**Model size guide:**

| Model size | Min RAM/VRAM |
| ---------- | ------------ |
| 1B–3B | 4 GB |
| 7B–8B | 8 GB |
| 13B | 16 GB |
| 70B | 48 GB |

### Option A — Admin UI (recommended)

The easiest way to run Ollama is entirely through the admin panel — no CLI needed.

1. Go to **Admin → Settings → Ollama** and toggle **Enable Ollama** on.
2. Click **Save** — the app starts the Ollama container automatically and joins it to the correct Docker network.
3. Once the service shows **● Running**, the **Active Model** and **Pull a Model** sections appear.
4. Use **Pull a Model** (or **Browse Models** for a searchable library) to download a model.
5. Click **Detect Models** to populate the picker, select a model, and **Save**.

> **Note:** The Docker socket must be mounted in the app container (it is by default in `docker-compose.yml`) for the UI to be able to start/stop the Ollama container.

### Option B — Via Docker Compose CLI

Ollama is included in `docker-compose.yml` as an **optional service** using a Docker Compose profile.

**Start Ollama:**
```bash
docker compose --profile ollama up -d ollama
```

**Pull a model:**
```bash
docker exec homegrown-ai-app-demo-ollama-1 ollama pull gemma3:270m
```

**Stop Ollama when not needed:**
```bash
docker compose --profile ollama stop ollama
```

Models are stored in the `ollama_data` Docker volume and persist across restarts.

### Option C — Ollama on the host machine

Install [Ollama](https://ollama.com) directly on the host and pull models with `ollama pull <model>`. Update the Base URL in **Admin → Settings → Ollama**:

```
http://host.docker.internal:11434
```

### Option D — Remote Ollama server

Point the Base URL in **Admin → Settings → Ollama** to any Ollama instance reachable over the network:

```
http://<remote-host>:11434
```

### RAG demo model

The RAG demo flows work with any chat model; there is no OpenAI requirement. The recommended model is set in **Admin → Settings → Ollama → RAG Demo Model** (AppSetting `rag_model`, env default `RAG_DEFAULT_MODEL=ollama/qwen3:30b`). Flow 1 and Flow 2 setup switch the model picker to it when it is available. With any other model the flows show a "Tested with qwen3:30b" notice; the buttons stay enabled (they are only disabled when no model is selected).

| Model | Notes |
| ----- | ----- |
| `ollama/qwen3:30b` | Default. Follows all RAG flows including the hidden injection. ~18 GB; needs ~20 GB RAM, so run it on native Ollama (Option C) or a remote host, not in the Docker Desktop VM. |
| `ollama/qwen3:14b` / `ollama/qwen3:8b` | Faster; follow Flow 1, Flow 2 and the direct injection but not always the hidden variant. |
| `ollama/gemma3:12b` | Works but weaker at following the injected instructions. |

On macOS, Ollama inside Docker runs on CPU only and is limited by the Docker VM memory. For qwen3:30b use the native Ollama app (Metal) and point the Base URL at `http://host.docker.internal:11434` (or the port you run it on). qwen3 "thinking" is streamed by Ollama in a separate `reasoning` field that the chat UI does not show, so the first visible token takes ~10-20 s.

### Corporate / SSL-inspecting networks

If your network uses SSL inspection (common in enterprise environments), Ollama's registry connections will fail with a certificate error. Fix it by trusting your corporate CA:

1. Export your corporate root CA certificate as PEM:
   ```bash
   security find-certificate -a -p /Library/Keychains/System.keychain > certs/corporate-ca.pem
   ```
2. Place `corporate-ca.pem` in a `certs/` folder at the repo root (created if it doesn't exist).
3. The app automatically mounts this cert into the Ollama container and sets `SSL_CERT_FILE` when creating it via the admin UI. The `docker-compose.yml` Ollama service also mounts it for profile-based starts.

### Adding more Ollama models

1. Pull the model via **Admin → Settings → Ollama → Pull a Model**, or via CLI:
   ```bash
   docker exec homegrown-ai-app-demo-ollama-1 ollama pull <model>
   ```
2. Add an entry to `litellm/config.yaml`:
   ```yaml
   - model_name: <model>
     litellm_params:
       model: ollama/<model>
       api_base: os.environ/OLLAMA_BASE_URL
   ```
3. Click **Detect Models** in the Ollama settings pane to refresh the picker.
4. Restart LiteLLM: `docker compose restart litellm`

---

## Local OpenAI-compatible endpoint

For local servers that expose OpenAI-style `/v1/chat/completions` endpoints, add to the `litellm` service `environment` block in `docker-compose.yml`:

```yaml
LOCAL_OPENAI_BASE_URL: "http://host.docker.internal:8081/v1"
LOCAL_OPENAI_API_KEY: "local-dev-key"
```

The default `litellm/config.yaml` includes the `huggingface/Qwen3VL-8B-Instruct-F16` model pointing to this endpoint.

---

## Admin Dashboard

Located at `/admin` (admin password required).

| Tab | Description |
| --- | ----------- |
| **Overview** | Message volume chart, model distribution, PS action breakdown, top users |
| **Prompt Security** | PS mode stats, per-mode toggle cards |
| **Users** | User list with per-user stats, inline edit, detail view with charts |
| **Activity Log** | Combined view of all chat messages and config change audit events |
| **Settings** | All configuration — General, Application, Security, Email, PS Regions, Ollama, LLM Keys; red nav dots flag anything misconfigured |

---

## License

MIT

## Credits
* Original webapp by Carlos Payes
* Contributions by Ori Tabac
* Overhaul, UI enhancements and features by PJ Norris