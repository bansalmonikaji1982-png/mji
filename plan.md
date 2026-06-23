# Nive AI — Development Plan (Updated)

## Objectives
- Deliver a **production-ready V1** AI-powered “Code & Marketing Solutions” hub: multi-conversation chat UI, solution selector, model selection (friendly names), markdown rendering, code syntax highlighting, copy/regenerate, theme toggle.
- Provide a reliable **end-to-end workflow**: *user message → backend → HF proxy → streamed model reply (+ optional reasoning_content) → persisted to MongoDB → rendered in UI*.
- Support **JWT authentication** (register/login/logout) with per-user data isolation.
- Support **file/image uploads** with clear validation and attachment UX.
- Implement **Razorpay payments** (subscriptions + credit packs) with correct post-payment activation and credit accounting.
- Add product attribution branding: **“Powered by NVIDIA Nemotron, AWS, and Google Infrastructure”** across eligible UI surfaces.
- Ensure **24/7 reliability** expectations are met via operational hardening: robust payment verification, resilient streaming, monitoring/logging, and deployment readiness.
- Confirm feature completeness via automated + manual testing (frontend + backend).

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

**Frontend (React + shadcn/ui) — implemented**
- ChatGPT-like layout:
  - Left sidebar: conversation list, new chat, rename/delete, user menu.
  - Header: model selector + theme toggle.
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
- End-to-end automated test pass: **100% success rate** for authentication, chat, sidebar, model selector, theme toggle, conversation CRUD, and core UX.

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

### Phase 5 — Payments (Razorpay) + subscription/credits ✅ **Implemented, E2E testing pending**
**User stories**
1. As a user, I can subscribe to a monthly plan using Razorpay.
2. As a user, I can buy credit packs.
3. As a user, after payment success my **plan activates immediately** and credits update.
4. As a developer, payment verification is secure and idempotent.

**What was implemented**
- Pricing UI with INR plans + credit packs.
- Backend endpoints (naming may vary by route):
  - `GET /api/pricing/plans`
  - `POST /api/payment/create-order`
  - `POST /api/payment/verify`
  - `GET /api/user/subscription`
- Database collections/records:
  - `orders`, `subscriptions`, `credits` updated based on verified payments.

**Known issue (historical) & status**
- Prior complaint: payment deducted but plan not activated.
- Backend verification logic has been updated and manually validated in DB once.
- **Remaining work:** run full end-to-end verification tests (frontend handler → verify endpoint → DB updates) and ensure failures produce actionable UX messaging.

---

### Phase 6 — UI Pivot: “Code & Marketing Solutions” hub ✅ **UI completed; behavior pending**
**User stories**
1. As a user, I can choose a solution mode (e.g., Code Generator, SEO, Ad Copy) and the UI reflects it.
2. As a user, solution selection persists per conversation.

**What was implemented**
- Solution picker UI (`SolutionPicker.js`) and header solution selector.
- Updated dashboard layout and fixed corrupted `ChatHeader.js`.
- Conversation record stores `solution_type` and restores it when loading a conversation.

**Gap**
- Solution selection is not yet enforcing specialized behavior at the model layer (system prompt mapping missing).

---

### Phase 7 — Solution-Specific AI Logic (System prompt mapping) 🚧 **Planned (P0)**
**Goal**
Make solution modes functional by injecting a tailored `system` message before sending to the HF proxy.

**Implementation steps**
- **Backend (`/app/backend/server.py`)**
  - Define a canonical mapping: `solution_type → system prompt`.
  - In `/api/chat/send` (and regenerate if appropriate), prepend system message to the outgoing `messages` array based on `solution_type`.
  - Ensure the system prompt is not duplicated when regenerating (or handle cleanly).
  - Persist `solution_type` on conversation creation/update.
- **Frontend (`ChatPage.js`)**
  - Ensure `solution_type` is always sent in payload (already present) and that new chats set it correctly.

**Deliverables**
- Deterministic, testable prompt mapping for:
  - `chat`
  - `code_generate`, `code_debug`, `code_optimize`, `code_explain`, `code_convert`
  - `marketing_content`, `marketing_seo`, `marketing_social`, `marketing_email`, `marketing_ads`, `marketing_brand`

---

### Phase 8 — Attribution Branding: “Powered by NVIDIA Nemotron, AWS, and Google Infrastructure” 🚧 **Planned (P0)**
**Goal**
Add professional attribution and infrastructure confidence messaging across eligible UI surfaces.

**Placement requirements**
1. Login/Register pages (footer area)
2. Chat empty state
3. Pricing page footer
4. Sidebar footer
5. Chat header or message footer (subtle)

**Implementation steps**
- Create a small reusable UI component, e.g. `PoweredByBadge` or `PoweredByFooter` with muted text and optional small badges.
- Add to:
  - `LoginPage.js` and `RegisterPage.js` (footer under auth card)
  - `EmptyState.js` (below “Powered by model” line, or replace with combined statement)
  - `PricingPage.js` (footer/FAQ section)
  - `Sidebar.js` (bottom area above logout/profile)
  - `ChatHeader.js` (subtle line under header controls) or assistant message footer (choose one to avoid clutter)
- Ensure it works in dark/light themes and is non-intrusive (muted foreground).

**Note**
- This is a change from the earlier “no provider branding” constraint and supersedes it.

---

### Phase 9 — Reliability & 24/7 Readiness Hardening 🚧 **Planned (P1)**
**Goal**
Meet the expectation: “even when you sleep, the app works perfectly.”

**Scope**
- Payment reliability:
  - Idempotent verify flow (avoid double-credit/activation)
  - Clear error handling for verify failures
  - Optional webhook support (if desired) as an additional safety net
- Chat reliability:
  - Timeouts, retries with backoff for upstream HF proxy failures
  - Better frontend error states for streaming interruptions
  - Abort/stop streaming stability
- Operational readiness:
  - Structured logging (request IDs, user IDs, order IDs)
  - Health endpoint(s) and basic monitoring hooks
  - Environment validation on startup (fail fast if Razorpay keys missing)

---

### Phase 10 — Final QA & polish 🚧 **Next after P0 items**
**What will be verified**
- Solution modes produce noticeably different outputs.
- Razorpay payments activate plans/credits correctly every time.
- Branding appears in all required places and remains subtle/professional.
- Uploads still work inside the new UI flows.
- No regressions in conversation CRUD, model switching, thinking blocks, markdown/code copy.

**Testing**
- Run automated testing agent (frontend + backend) and add a new test report iteration.
- Manual E2E:
  - Create subscription order → pay → verify → check DB (`orders`, `subscriptions`, `credits`) → refresh UI.
  - Create new chat for each solution type and validate prompt behavior.

---

## Next Actions
1. **P0:** Implement solution-specific system prompt mapping (Phase 7).
2. **P0:** Add “Powered by NVIDIA Nemotron, AWS, and Google Infrastructure” across UI surfaces (Phase 8).
3. **P0:** Run end-to-end Razorpay payment verification testing (Phase 5 testing completion).
4. **P1:** Reliability hardening for chat streaming + payments + environment validation (Phase 9).
5. **P1:** Re-test uploads in the revamped solutions UI.

---

## Success Criteria (Current Status)
- ✅ Phase 1: POC scripts reliably return assistant content; streaming + schema confirmed; model mapping frozen.
- ✅ Phase 2: UI supports multi-conversation chat, model selection, markdown+code, copy/regenerate, theme toggle, and “Thinking…” collapse.
- ✅ Phase 3: Conversations/messages persist in MongoDB; uploads work end-to-end.
- ✅ Phase 4: JWT auth protects data; multi-user flows validated.
- 🟡 Phase 5: Razorpay integrated; **E2E verification/activation testing pending**.
- 🟡 Phase 6: Solutions UI implemented; **behavior mapping pending**.
- ⏳ Phase 8: Attribution branding rollout pending.
- ⏳ Phase 9: Reliability hardening pending.
