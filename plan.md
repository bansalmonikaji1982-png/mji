# Nive AI — Development Plan (Updated)

## Objectives
- Deliver a **production-ready V1** ChatGPT-like web app: multi-conversation chat UI, model selection (friendly names), markdown rendering, code syntax highlighting, copy/regenerate, theme toggle.
- Provide a reliable **end-to-end workflow**: *user message → backend → HF proxy → streamed model reply (+ optional reasoning_content) → persisted to MongoDB → rendered in UI*.
- Support **JWT authentication** (register/login/logout) with per-user data isolation.
- Support **file/image uploads** with clear validation and attachment UX.
- Ensure **no Nvidia/Nemotron branding** appears anywhere in the UI (only friendly model names).
- Confirm feature completeness via automated + manual testing.

---

## Implementation Steps (Phased)

### Phase 1 — Core POC (Isolation: API + model switch + reasoning) ✅ **Completed**
**User stories**
1. As a user, I can send a message and receive an AI reply via the proxy endpoint.
2. As a user, I can switch models and see responses come from the selected model.
3. As a user, I can see a collapsible “Thinking…” section when reasoning is returned.
4. As a user, I can handle errors (timeouts/4xx/5xx) and see a helpful message.
5. As a developer, I can log request/response IDs and payloads (sanitized) to debug.

**What was done**
- Validated the Hugging Face proxy endpoint: `POST https://4idn-my-lovable-api.hf.space/v1/chat/completions`.
- Confirmed the proxy requires a `model` field.
- Confirmed **SSE streaming** response format (`data: {...}` chunks + `[DONE]`).
- Confirmed response schema is OpenAI-compatible with `choices[].delta.content` and supports `reasoning_content` field (present; may be null depending on model/prompt).
- Probed model IDs and finalized a stable mapping.

**Deliverables**
- POC script(s) to validate request/response shape and streaming behavior.
- Frozen model mapping (friendly names → model IDs):
  - **Ultra** → `meta/llama-3.3-70b-instruct`
  - **Pro** → `nvidia/llama-3.3-nemotron-super-49b-v1`
  - **Balanced** → `nvidia/nemotron-mini-4b-instruct`
  - **Compact** → `meta/llama-3.2-3b-instruct`
  - **Fast** → `meta/llama-3.2-3b-instruct`

---

### Phase 2 — V1 App Development (Core UX + persistence + streaming) ✅ **Completed**
**User stories**
1. As a user, I can start a new conversation and send messages in a chat UI.
2. As a user, I can select a model (friendly names) before sending a message.
3. As a user, I can read markdown responses with code highlighting.
4. As a user, I can expand/collapse “Thinking…” for each assistant message (when present).
5. As a user, I can regenerate the last assistant response.

**Backend (FastAPI) — implemented**
- Endpoints:
  - `GET /api/models` (friendly model list)
  - `GET /api/conversations`, `POST /api/conversations`, `PATCH /api/conversations/{id}`, `DELETE /api/conversations/{id}`
  - `GET /api/conversations/{id}` (conversation + messages)
  - `POST /api/chat/send` (SSE streaming passthrough; persists messages)
  - `POST /api/chat/regenerate` (SSE streaming; replaces last assistant message)
- Streaming implementation:
  - Proxies upstream HF streaming chunks to the frontend.
  - Accumulates assistant content server-side and persists final message content to MongoDB.
- Persistence:
  - MongoDB collections for users, conversations, messages, and uploaded files.

**Frontend (React + shadcn/ui) — implemented**
- ChatGPT-like layout:
  - Left sidebar: conversation list, new chat, rename/delete, user menu.
  - Header: model selector + dark/light toggle.
  - Main panel: streamed messages, markdown rendering, code highlighting.
- Message actions:
  - Copy message
  - Regenerate last assistant response
- Reasoning:
  - Collapsible “Thinking…” block for messages with `reasoning_content`.
- UX details:
  - Dark mode default
  - Responsive layout w/ mobile sidebar sheet
  - Enter to send / Shift+Enter for newline

**Testing**
- End-to-end automated test pass: **100% success rate** for authentication, chat, sidebar, model selector, theme toggle, conversation CRUD, copy/regenerate presence, and branding constraints.

---

### Phase 3 — Persistence + Uploads (MongoDB + files/images) ✅ **Completed**
**User stories**
1. As a user, I can refresh and still see my conversation list and messages.
2. As a user, I can upload an image/file and see it attached to my message.
3. As a user, uploaded files are stored and retrievable.
4. As a user, the app rejects large/unsupported files with clear errors.

**What was implemented**
- Upload API:
  - `POST /api/upload` (multipart)
  - `GET /api/files/{file_id}` (returns metadata + data URL)
- Validation:
  - Max size: **10MB**
  - Allowed types: images (jpeg/png/gif/webp), pdf, txt
- Storage:
  - Stored in MongoDB with base64 encoding for MVP simplicity.
- UI:
  - Attachment picker in composer and attachment chips displayed pre-send.

---

### Phase 4 — Authentication (JWT) + hardening ✅ **Completed**
**User stories**
1. As a user, I can register and login with email/password.
2. As a user, my conversations are private to my account.
3. As a user, I stay logged in across refresh until token expiry.
4. As a user, I can logout.

**What was implemented**
- Auth endpoints:
  - `POST /api/auth/register`
  - `POST /api/auth/login`
  - `GET /api/auth/me`
- Password hashing: bcrypt
- JWT access token:
  - Stored in localStorage on frontend
  - Protected routes for conversations/messages/uploads
- Frontend:
  - Login/Register pages
  - Route guards for protected/public routes
  - User menu includes sign out

---

### Phase 5 — Final QA & polish ✅ **Completed**
**What was verified**
- Core flows work end-to-end:
  - register/login → create chat → stream responses → history persists → regenerate → copy
- Markdown + code highlighting confirmed with code samples.
- Theme toggle works; dark default.
- No forbidden branding in UI (only friendly model names shown).
- Stability:
  - Frontend build issues resolved by pinning `webpack-dev-server` to a compatible version.

---

## Next Actions
1. **User acceptance testing (UAT):** gather feedback on onboarding, chat UX, and model naming.
2. **Reliability hardening:** add retries/backoff and clearer frontend error states for upstream API failures.
3. **Upload improvements (optional):** better attachment rendering (inline image preview, PDF link), and optional text extraction for PDFs.
4. **Security/ops (optional):** rotate JWT secret, enforce stronger password policy, rate limiting, and move file storage from base64-in-Mongo to object storage.

---

## Success Criteria (Current Status)
- ✅ Phase 1: POC scripts reliably return assistant content; streaming + schema confirmed; model mapping frozen.
- ✅ Phase 2: UI supports multi-conversation chat, model selection, markdown+code, copy/regenerate, theme toggle, and “Thinking…” collapse.
- ✅ Phase 3: Conversations/messages persist in MongoDB; uploads work end-to-end.
- ✅ Phase 4: JWT auth protects data; multi-user flows validated.
- ✅ Phase 5: Automated + manual QA pass; stable UX; no forbidden branding in UI.
