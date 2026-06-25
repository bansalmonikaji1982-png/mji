# Nive AI — Development Plan (Updated)

## Objectives
- Deliver a **production-ready V1** AI-powered “Code, Marketing & Media Solutions” hub:
  - Multi-conversation chat UI
  - Solution selector (Chat / Code / Marketing / Image modes)
  - Model selection (friendly names)
  - Streaming responses + “Thinking…” blocks (reasoning when present)
  - Markdown + code syntax highlighting
  - Copy / regenerate actions
  - Dark/light mode toggle
- Provide a reliable **end-to-end workflow**:
  - *user message → backend → HF proxy → streamed model reply (+ optional reasoning_content) → persisted to MongoDB → rendered in UI*
- Support **JWT authentication** (register/login/logout) with per-user data isolation.
- Support **file/image uploads** with clear validation and attachment UX.
- Implement **Razorpay payments** (subscriptions + credit packs) with correct post-payment activation and credit accounting.
- Support **international customers**:
  - Show a clear CTA on Pricing for users outside India to request international purchase options.
  - Collect inquiry details (email/name/country/message) securely.
- Show explicit infrastructure/product attribution across the app:
  - **“Powered by NVIDIA Nemotron, AWS, and Google Infrastructure”** (in eligible UI surfaces).
- Ensure **24/7 reliability** expectations are met via operational hardening:
  - robust payment verification (idempotent)
  - resilient streaming UX
  - monitoring/logging and deployment readiness
  - basic abuse protection (rate limiting)
- Confirm feature completeness via automated + manual testing (frontend + backend) and user acceptance.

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
- Confirmed response schema is OpenAI-compatible with `choices[].delta.content` and supports `reasoning_content` field.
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
  - `GET /api/models`
  - `GET /api/conversations`, `POST /api/conversations`, `PATCH /api/conversations/{id}`, `DELETE /api/conversations/{id}`
  - `GET /api/conversations/{id}`
  - `POST /api/chat/send` (SSE streaming; persists messages)
  - `POST /api/chat/regenerate` (SSE streaming)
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

### Phase 4 — Authentication (JWT) + baseline hardening ✅ **Completed**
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

### Phase 5 — Payments (Razorpay) + subscription/credits ✅ **Implemented; E2E activation verification remains a release gate**
**User stories**
1. As a user, I can subscribe to a monthly plan using Razorpay.
2. As a user, I can buy credit packs.
3. As a user, after payment success my **plan activates immediately** and credits update.
4. As a developer, payment verification is secure and idempotent.

**What was implemented**
- Pricing UI with INR plans + credit packs.
- Backend endpoints:
  - `GET /api/pricing/plans`
  - `POST /api/payment/create-order`
  - `POST /api/payment/verify`
  - `GET /api/user/subscription`
- Database collections/records:
  - `orders`, `subscriptions`, `credits` updated based on verified payments.

**Status**
- Known historical issue: payment deducted but plan not activated.
- Backend verification logic was updated previously and validated manually once.
- **Remaining work:** run a full end-to-end payment test (frontend checkout success → verify → DB updates → UI refresh) in a controlled environment before production.

---

### Phase 6 — UI Pivot: “Code & Marketing Solutions” hub ✅ **Completed**
**User stories**
1. As a user, I can choose a solution mode (e.g., Code Generator, SEO, Ad Copy) and the UI reflects it.
2. As a user, solution selection persists per conversation.

**What was implemented**
- Solution picker UI (`SolutionPicker.js`) and header solution selector.
- Updated dashboard layout and fixed corrupted `ChatHeader.js`.
- Conversation record stores `solution_type` and restores it when loading a conversation.

---

### Phase 7 — Solution-Specific AI Logic (System prompt mapping) ✅ **Completed (P0)**
**Goal**
Make solution modes functional by injecting a tailored `system` message before sending to the HF proxy.

**What was implemented**
- Backend (`/app/backend/server.py`):
  - Canonical mapping exists in `SOLUTION_TYPES` with per-solution `system_prompt`.
  - `/api/chat/send` prepends the appropriate `system` prompt based on `solution_type`.
  - `/api/chat/regenerate` reuses the persisted conversation `solution_type`.
  - `solution_type` persisted and restored per conversation.

**Verified outcomes**
- Code solutions produce code-focused responses.
- Marketing solutions produce marketing-focused responses.

---

### Phase 8 — Attribution Branding: “Powered by NVIDIA Nemotron, AWS, and Google Infrastructure” ✅ **Completed (P0)**
**Goal**
Add professional attribution and infrastructure confidence messaging across eligible UI surfaces.

**What was implemented**
- Reusable component: `/app/frontend/src/components/PoweredBy.js`.
- Branding placements verified in all required surfaces:
  1. Login page footer
  2. Register page footer
  3. Chat empty state
  4. Pricing page footer
  5. Sidebar plan section

**Testing**
- Confirmed visually via screenshots and automated verification.

---

### Phase 9 — Reliability & 24/7 Readiness Hardening ✅ **Partially Completed (P0/P1 mix)**
**Goal**
Meet the expectation: “even when you sleep, the app works perfectly.”

**What was completed (security + readiness upgrades)**
- **Deployment readiness fixes**:
  - Moved HF proxy URL to environment (`HF_API_URL`) and updated backend to load from env.
  - Optimized conversations query to avoid N+1 message counts via aggregation.
- **Abuse protection + validation**:
  - Added **SlowAPI** rate limiter to FastAPI app.
  - Added input sanitization utilities (control chars stripping, max length caps).
  - Added email validation (email-validator).

**Remaining scope (still planned)**
- Payment reliability:
  - Idempotent verify flow (avoid double-credit/activation)
  - Clear error handling + UI messaging for verify failures
  - **Webhook support** as an additional safety net (recommended)
- Chat reliability:
  - Timeouts and retry/backoff strategies for upstream HF proxy failures
  - Better frontend streaming interruption handling
  - Abort/stop streaming stability and recovery UX
- Operational readiness:
  - Structured logging (request IDs, user IDs, order IDs)
  - Health endpoint(s) and basic monitoring hooks
  - Environment validation on startup (fail fast if Razorpay keys missing)

---

### Phase 10 — International Purchase Support ✅ **Completed (P0)**
**Goal**
Support users outside India who can’t pay in INR.

**What was implemented**
- Pricing UI:
  - Added **International Customers** section with a clear CTA.
  - Added **International Inquiry modal** collecting: name, email, country, optional message.
  - Improved footer layout and added trust badges (Secure Payments / 24-7 Support / Growing Community).
- Backend:
  - `POST /api/inquiries/international`
  - Rate-limited endpoint (**3/minute**) and validates/sanitizes all fields.
  - Stores inquiries in `international_inquiries` collection.

**Testing**
- Verified UI flow (button → modal → form fields).
- Backend server restart + endpoint registration verified.

---

### Phase 11 — Final QA & polish 🚧 **Next after Phase 9 and Payment E2E**
**What will be verified**
- Razorpay payments activate plans/credits correctly every time.
- Uploads still work inside the new solutions UI flows.
- No regressions in conversation CRUD, model switching, thinking blocks, markdown/code copy.
- International inquiry submissions are stored reliably and are rate-limited.
- Branding remains subtle/professional in dark and light themes.

**Testing**
- Automated testing agent run (frontend + backend) and store test report.
- Manual E2E:
  - Create subscription order → pay → verify → check DB (`orders`, `subscriptions`, `credits`) → refresh UI.
  - Repeat for credit packs.

---

## Next Actions
1. **P0 (Release Gate):** Run end-to-end Razorpay payment verification testing (checkout → verify → DB update → UI refresh).
2. **P1:** Implement webhook support for payment verification redundancy (Phase 9 scope).
3. **P1:** Reliability hardening for chat streaming + operational monitoring/health.
4. **P1:** Re-test uploads in the revamped solutions UI.
5. **UAT:** User acceptance testing for solutions behavior, UX polish, and pricing flow (including international inquiry).

---

## Success Criteria (Current Status)
- ✅ Phase 1: POC scripts reliably return assistant content; streaming + schema confirmed; model mapping frozen.
- ✅ Phase 2: UI supports multi-conversation chat, model selection, markdown+code, copy/regenerate, theme toggle, and “Thinking…” collapse.
- ✅ Phase 3: Conversations/messages persist in MongoDB; uploads work end-to-end.
- ✅ Phase 4: JWT auth protects data; multi-user flows validated.
- 🟡 Phase 5: Razorpay integrated; **E2E verification/activation testing is still required before production release**.
- ✅ Phase 6: Solutions UI implemented and stable.
- ✅ Phase 7: Solution-specific system prompts implemented and verified.
- ✅ Phase 8: Attribution branding implemented and verified across 5 required surfaces.
- 🟡 Phase 9: Reliability hardening partially complete (env-driven config, DB query optimization, rate limiting); remaining items pending.
- ✅ Phase 10: International purchase inquiry support implemented and tested.
- ⏳ Phase 11: Final QA/UAT pending.

---

## Test Status (Latest)
- ✅ Comprehensive testing agent run: **100% pass rate** (frontend + backend)
- Test report: `/app/test_reports/iteration_3.json`
