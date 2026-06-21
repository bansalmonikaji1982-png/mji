# Nive AI — Development Plan

## Objectives
- Prove the **core workflow** works reliably: *chat messages → HF proxy → model reply (+ optional reasoning_content) → render in UI*.
- Deliver a V1 ChatGPT-like web app: multi-conversation chat UI, model selection (friendly names), markdown rendering, copy/regenerate, theme toggle.
- Add persistence (MongoDB), uploads, and then JWT auth without breaking the core experience.
- Ensure **no Nvidia/Nemotron branding** appears in UI (only friendly model names).

---

## Implementation Steps (Phased)

### Phase 1 — Core POC (Isolation: API + model switch + reasoning)
**User stories**
1. As a user, I can send a message and receive an AI reply via the proxy endpoint.
2. As a user, I can switch models and see responses come from the selected model.
3. As a user, I can see a collapsible “Thinking…” section when reasoning is returned.
4. As a user, I can handle errors (timeouts/4xx/5xx) and see a helpful message.
5. As a developer, I can log request/response IDs and payloads (sanitized) to debug.

**Steps**
- Websearch best practices for OpenAI-compatible `/v1/chat/completions` proxies + streaming + reasoning fields (format variance).
- Write a **standalone Python script** to:
  - Call `POST https://4idn-my-lovable-api.hf.space/v1/chat/completions` with sample `messages`.
  - Probe for supported optional fields (e.g., `model`, `stream`, `temperature`, etc.) safely.
  - Detect whether response includes `choices[].message.content` and/or `reasoning_content` variants.
  - Test each desired model identifier (or confirm mapping needed).
- Decide the **canonical internal response shape** for the app (content + optional reasoning + metadata).
- If streaming is supported: write a second script to verify SSE/chunk format; if not, plan non-streaming UI.
- **Do not proceed** until: all target models (or agreed subset) return stable responses and reasoning parsing is confirmed.

Deliverables
- `poc_chat.py` (and optional `poc_stream.py`) + notes on request/response schema.
- Model mapping table: *friendly name → backend model id*.

---

### Phase 2 — V1 App Development (Core UX, no auth, minimal persistence)
**User stories**
1. As a user, I can start a new conversation and send messages in a chat UI.
2. As a user, I can select a model (friendly names) before sending a message.
3. As a user, I can read markdown responses with code highlighting.
4. As a user, I can expand/collapse “Thinking…” for each assistant message (when present).
5. As a user, I can regenerate the last assistant response.

**Backend (FastAPI) — V1**
- Create API endpoints:
  - `POST /api/chat/send` (accept conversation_id, model_key, messages)
  - `POST /api/chat/regenerate`
  - (Optional) `GET /api/models` returns friendly model list
- Implement HF proxy client with:
  - Robust error handling + retries/backoff where safe
  - Response normalization (content + reasoning)
  - Optional streaming passthrough if Phase 1 confirms
- Temporary in-memory store (or simple Mongo without auth) for conversations to unblock UX.

**Frontend (React + shadcn/ui) — V1**
- Layout: left sidebar (conversations), main chat panel, top model selector + theme toggle.
- Message components:
  - Markdown renderer + syntax highlighting
  - Collapsible “Thinking…” block
  - Copy button (per message)
  - Regenerate button (assistant message or toolbar)
- Conversation UX:
  - Create/rename/delete (MVP: create + select + delete)
  - Empty states + loading indicators
  - Basic responsive behavior
- Ensure UI model names are friendly (e.g., “Ultra”, “Balanced”, “Compact”, “Max”).

**Phase 2 Testing (E2E round)**
- Run through: new chat → send → response → switch model → regenerate → copy → theme toggle.
- Verify no branding leaks in UI strings.

---

### Phase 3 — Persistence + Uploads (MongoDB + files/images)
**User stories**
1. As a user, I can refresh and still see my conversation list and messages.
2. As a user, I can upload an image/file and see it attached to my message.
3. As a user, uploaded files are stored and retrievable for the conversation.
4. As a user, the app handles large files with clear size/type errors.
5. As a user, I can delete a conversation and its attachments.

**Steps**
- Design MongoDB schemas:
  - Users (later), Conversations, Messages, Attachments
- Implement Mongo repositories + indexes (user_id, conversation_id, timestamps).
- Upload pipeline (MVP):
  - `POST /api/uploads` (multipart)
  - Store files (local disk or S3-like if available) + metadata in Mongo
  - Attach file references to a message
- Decide how uploads affect model input (MVP options):
  - Include filenames + extracted text for supported docs
  - For images: store and optionally send a placeholder description (unless vision supported)
- Add UI attachment picker + attachment list per message.

**Phase 3 Testing (E2E round)**
- Create convo → send messages → reload → verify persisted.
- Upload file/image → verify stored + displayed + survives reload.

---

### Phase 4 — Authentication (JWT) + hardening
**User stories**
1. As a user, I can register and login with email/password.
2. As a user, my conversations are private to my account.
3. As a user, I stay logged in across refresh until token expiry.
4. As a user, I can logout and the app clears local data.
5. As a user, invalid tokens route me back to login gracefully.

**Steps**
- Add auth endpoints: `POST /api/auth/register`, `POST /api/auth/login`, `POST /api/auth/refresh` (optional).
- Password hashing (bcrypt/argon2), JWT access token, optional refresh token.
- Protect conversation/message/upload routes; migrate existing data strategy (dev-only).
- Frontend auth pages + route guards.

**Phase 4 Testing (E2E round)**
- Register/login → create chats → verify isolation across two users.

---

### Phase 5 — Final QA & polish
**User stories**
1. As a user, errors are understandable and never lose my typed message.
2. As a user, long chats remain performant.
3. As a user, keyboard shortcuts work for send/new chat (MVP: Enter/Shift+Enter).
4. As a user, the app works on mobile widths.
5. As a user, the UI feels consistent in light/dark themes.

**Steps**
- Load/perf testing for long conversations.
- Security checks: JWT storage strategy, CORS, file validation.
- Regression pass over all core flows.

---

## Next Actions
1. Run Phase 1 websearch + create `poc_chat.py` to confirm request fields, response schema, and model IDs.
2. Confirm streaming support (SSE/chunks) via a POC script.
3. Produce the model mapping (friendly names → actual model identifiers) and freeze it.
4. After POC success, scaffold FastAPI + React app and implement Phase 2 V1 in one cohesive pass.

---

## Success Criteria
- Phase 1: POC scripts reliably return assistant content for all chosen models; reasoning parsing verified; streaming decision made.
- Phase 2: V1 UI supports multi-conversation chat, model selection, markdown+code, copy/regenerate, theme toggle, and “Thinking…” collapse.
- Phase 3: Conversations + messages persist in MongoDB; uploads work end-to-end.
- Phase 4: JWT auth protects data; multi-user isolation verified.
- Phase 5: No major regressions; stable UX across common browsers; no forbidden branding in UI.
