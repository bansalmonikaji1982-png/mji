{
  "design_system_name": "Nive AI — Ink/Slate Premium (Dark-first)",
  "brand_attributes": [
    "premium",
    "trustworthy",
    "quietly-confident",
    "minimal",
    "engineering-grade",
    "international-SaaS"
  ],
  "north_star": {
    "goal": "Make Nive AI feel like OpenAI/Vercel/Linear quality: calm surfaces, precise typography, restrained accents, and strong trust signals.",
    "anti_goals": [
      "No neon gradients everywhere",
      "No glossy/glow spam",
      "No busy background photos",
      "No cheap badges/over-saturated colors",
      "No centered-everything layouts"
    ]
  },
  "palette": {
    "notes": [
      "Dark mode is default. Use luminance steps (bg → surface → elevated) instead of heavy shadows.",
      "Accent is teal/cyan (trust + innovation). Avoid purple entirely.",
      "Gradients are decorative only and must stay under 20% viewport area."
    ],
    "tokens_css": {
      "path": "/app/frontend/src/index.css",
      "instructions": [
        "Keep shadcn semantic tokens (background/foreground/card/border/ring).",
        "Replace any photo-based .bg-pattern with a subtle noise overlay or abstract texture (optional).",
        "Prefer solid surfaces; use gradients only as subtle radial glows behind hero/header areas."
      ],
      "recommended_css_variables": {
        "dark": {
          "--background": "220 18% 6%",
          "--foreground": "210 20% 96%",
          "--card": "220 16% 10%",
          "--card-foreground": "210 20% 96%",
          "--popover": "220 16% 10%",
          "--popover-foreground": "210 20% 96%",
          "--secondary": "220 14% 14%",
          "--secondary-foreground": "210 20% 96%",
          "--muted": "220 14% 14%",
          "--muted-foreground": "215 12% 72%",
          "--accent": "220 14% 14%",
          "--accent-foreground": "210 20% 96%",
          "--border": "220 12% 20%",
          "--input": "220 12% 20%",
          "--primary": "165 72% 45%",
          "--primary-foreground": "220 18% 6%",
          "--ring": "195 90% 50%",
          "--success": "165 72% 45%",
          "--warning": "38 92% 55%",
          "--danger": "0 72% 55%",
          "--info": "195 90% 50%"
        }
      }
    },
    "semantic_usage": {
      "background": "App shell background",
      "card": "Panels: sidebar, chat surface, pricing cards",
      "secondary": "Hover/selected rows, subtle fills",
      "border": "Hairline separators",
      "primary": "Primary CTA + active states",
      "ring": "Focus outline + keyboard navigation"
    },
    "component_color_rules": [
      "Buttons: primary uses solid primary; secondary uses outline with border; ghost uses transparent with hover fill.",
      "Links: use info/cyan for inline links; underline on hover only.",
      "Badges: use muted backgrounds; avoid bright pills unless 'Popular' on pricing.",
      "Destructive actions: use destructive token; never use red gradients."
    ]
  },
  "typography": {
    "font_pairing": {
      "display": {
        "family": "Space Grotesk",
        "weights": [500, 600, 700],
        "usage": "App title, page headings, plan names, key numbers"
      },
      "body": {
        "family": "Figtree",
        "weights": [400, 500, 600],
        "usage": "Body text, chat messages, form labels"
      },
      "mono": {
        "family": "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, Liberation Mono, Courier New, monospace",
        "usage": "Code blocks, model IDs"
      }
    },
    "scale_tailwind": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl font-display font-semibold tracking-tight",
      "h2": "text-base md:text-lg text-muted-foreground",
      "section_title": "text-xl md:text-2xl font-display font-semibold",
      "body": "text-sm md:text-base leading-relaxed",
      "small": "text-xs text-muted-foreground"
    },
    "rules": [
      "Avoid all-caps for paragraphs; use sentence case.",
      "Use tighter tracking only for headings (tracking-tight).",
      "Chat messages: keep body size at text-sm on mobile, text-base on desktop."
    ]
  },
  "layout": {
    "grid_and_spacing": {
      "app_shell": {
        "desktop": "grid grid-cols-[280px_1fr]",
        "large": "2xl:grid-cols-[320px_1fr]",
        "mobile": "single column; sidebar becomes Sheet/Drawer",
        "gaps": "gap-0 (use borders/separators instead)"
      },
      "page_container": "max-w-6xl mx-auto px-4 sm:px-6 lg:px-8",
      "vertical_rhythm": [
        "Use py-10 for major sections",
        "Use space-y-6 for stacked blocks",
        "Use 2–3x more whitespace than current UI"
      ]
    },
    "information_architecture": {
      "header": [
        "Left: product mark + solution picker",
        "Center (optional): breadcrumbs / conversation title",
        "Right: model selector + credits/billing + profile menu"
      ],
      "sidebar": [
        "Top: New chat button",
        "Search conversations (Command component)",
        "Conversation groups: Today / Yesterday / Last 7 days",
        "Bottom: plan status + settings link"
      ],
      "chat": [
        "Message list with comfortable max width (max-w-3xl) and left alignment",
        "Composer pinned bottom with subtle blur",
        "Inline toolbars for message actions (copy, regenerate)"
      ]
    }
  },
  "components": {
    "component_path": {
      "shadcn_primary": "/app/frontend/src/components/ui",
      "use_these": [
        "button.jsx",
        "card.jsx",
        "input.jsx",
        "textarea.jsx",
        "tabs.jsx",
        "badge.jsx",
        "avatar.jsx",
        "dropdown-menu.jsx",
        "select.jsx",
        "separator.jsx",
        "scroll-area.jsx",
        "sheet.jsx",
        "dialog.jsx",
        "command.jsx",
        "tooltip.jsx",
        "sonner.jsx",
        "skeleton.jsx",
        "progress.jsx",
        "calendar.jsx"
      ]
    },
    "app_shell_patterns": {
      "sidebar_item": {
        "do": [
          "Use Button variant=ghost with justify-start",
          "Use subtle hover fill: bg-secondary/60",
          "Active state: bg-secondary + left accent border (2px)"
        ],
        "dont": [
          "Do not use transform translateX on hover (feels gimmicky)",
          "Do not use transition: all"
        ],
        "tailwind": "w-full justify-start gap-2 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:text-foreground hover:bg-secondary/60 data-[active=true]:bg-secondary data-[active=true]:text-foreground"
      },
      "topbar": {
        "tailwind": "sticky top-0 z-20 border-b bg-background/70 backdrop-blur supports-[backdrop-filter]:bg-background/50",
        "content": [
          "Use Separator between clusters",
          "Use Tooltip for icon-only actions"
        ]
      }
    },
    "chat_components": {
      "message_row": {
        "assistant": {
          "container": "flex gap-3",
          "bubble": "rounded-2xl border bg-card px-4 py-3 text-sm md:text-base leading-relaxed",
          "meta": "text-xs text-muted-foreground"
        },
        "user": {
          "container": "flex justify-end",
          "bubble": "rounded-2xl border bg-secondary px-4 py-3 text-sm md:text-base leading-relaxed"
        },
        "rules": [
          "Remove gradient message bubbles; use solid surfaces.",
          "Use a thin left accent bar only for assistant messages if desired (2px, primary/40)."
        ]
      },
      "composer": {
        "layout": "Textarea grows; actions right aligned",
        "tailwind": {
          "wrapper": "sticky bottom-0 border-t bg-background/70 backdrop-blur supports-[backdrop-filter]:bg-background/50",
          "inner": "mx-auto max-w-3xl px-4 py-4",
          "textarea": "min-h-[52px] resize-none rounded-2xl border bg-card/60 px-4 py-3 text-sm leading-relaxed focus-visible:ring-2 focus-visible:ring-ring",
          "actions": "mt-3 flex items-center justify-between gap-3"
        },
        "micro_interactions": [
          "Send button: scale-press (active:scale-[0.98])",
          "Textarea focus: ring appears (ring token), no glow",
          "Streaming: show subtle cursor + 'Stop generating' button"
        ]
      },
      "model_selector": {
        "component": "Select",
        "pattern": "Show model name + short description; keep it compact",
        "tailwind": "min-w-[180px]"
      },
      "solution_picker": {
        "component": "Tabs",
        "tabs": ["Code", "Marketing", "Images"],
        "style": "Segmented control with muted background; active tab uses card surface"
      }
    },
    "auth_components": {
      "layout": "Split-screen on desktop; single column on mobile",
      "left_panel": "Brand + trust bullets + small testimonial",
      "right_panel": "Card with form",
      "tailwind": {
        "page": "min-h-screen bg-background",
        "grid": "grid lg:grid-cols-2",
        "form_card": "mx-auto w-full max-w-md rounded-2xl border bg-card p-6 shadow-[0_20px_60px_rgba(0,0,0,0.35)]"
      },
      "trust_signals": [
        "Add 'Secure payments via Razorpay' line with lock icon",
        "Add 'No card stored' microcopy",
        "Add 'Cancel anytime'"
      ]
    },
    "pricing_components": {
      "layout": "3 plan cards + credit packs below",
      "plan_card": {
        "component": "Card",
        "style": "Bordered, no hover jump; use subtle border highlight",
        "tailwind": "rounded-2xl border bg-card p-6 hover:border-primary/40 transition-colors"
      },
      "featured_plan": {
        "style": "Top border accent (solid) + 'Most popular' badge",
        "tailwind": "relative overflow-hidden border-primary/50"
      },
      "cta": {
        "primary_button": "Button variant=default size=lg",
        "secondary_button": "Button variant=outline size=lg"
      }
    },
    "empty_states": {
      "pattern": [
        "Use Card with icon + title + 1 sentence + primary CTA",
        "Offer 3 suggested prompts as Buttons (ghost)"
      ],
      "skeletons": "Use shadcn Skeleton for message loading and pricing loading"
    }
  },
  "motion": {
    "library": "Framer Motion (already installed)",
    "principles": [
      "Motion should be quick and subtle: 160–220ms",
      "Use opacity + small translateY (6–10px) for entrances",
      "Avoid bouncy spring for enterprise feel"
    ],
    "recommended_transitions": {
      "standard": {"type": "tween", "duration": 0.18, "ease": [0.2, 0.8, 0.2, 1]},
      "enter": {"type": "tween", "duration": 0.22, "ease": [0.16, 1, 0.3, 1]}
    },
    "micro_interactions": [
      "Buttons: hover background shift + active scale 0.98",
      "Sidebar items: hover fill only (no translate)",
      "Cards: hover border-color only (no lift) for premium restraint",
      "Composer: subtle shadow appears only when textarea focused"
    ]
  },
  "accessibility": {
    "requirements": [
      "WCAG AA contrast for all text",
      "Visible focus ring using --ring",
      "Keyboard navigable sidebar + model selector",
      "Use aria-label for icon-only buttons"
    ],
    "testing": {
      "data_testid_rule": "All interactive and key informational elements MUST include data-testid in kebab-case describing role.",
      "examples": [
        "data-testid=\"auth-login-submit-button\"",
        "data-testid=\"chat-composer-textarea\"",
        "data-testid=\"chat-send-button\"",
        "data-testid=\"sidebar-new-chat-button\"",
        "data-testid=\"pricing-plan-pro-cta-button\"",
        "data-testid=\"model-selector-trigger\"",
        "data-testid=\"solution-picker-tabs\""
      ]
    }
  },
  "images": {
    "image_urls": [
      {
        "category": "background_texture_optional",
        "description": "Subtle grain texture overlay (use very low opacity 0.04–0.08). Prefer CSS noise; if using image, use as fixed background with mix-blend-mode: overlay.",
        "url": "https://images.pexels.com/photos/18599094/pexels-photo-18599094.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940"
      },
      {
        "category": "hero_glow_reference",
        "description": "Abstract gradient mesh reference for hero/header glow (do not use as full-page background; sample colors only).",
        "url": "https://images.unsplash.com/photo-1557683316-973673baf926?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85"
      }
    ]
  },
  "implementation_notes": {
    "instructions_to_main_agent": [
      "Remove/avoid any 'transition: all' usage (currently exists in App.css .sidebar-item). Replace with transition-colors/opacity/shadow only.",
      "Remove gradient-heavy message bubbles and pricing hover lifts; replace with solid surfaces + border emphasis.",
      "Replace photo-based .bg-pattern with CSS noise or keep it extremely subtle; photos read as 'template/scam'.",
      "Use shadcn components for all dropdowns/selects/dialogs/toasts; do not use raw HTML equivalents.",
      "Ensure dark mode is default by applying class 'dark' at root and using semantic tokens.",
      "Keep chat content left-aligned with max width; avoid centered chat columns.",
      "Add trust microcopy on pricing/auth: Razorpay secure, invoices, cancel anytime.",
      "All interactive elements must include data-testid attributes (kebab-case).",
      "Codebase is .js (not .tsx): write components in React .js with named exports for components and default exports for pages."
    ],
    "suggested_new_utilities": {
      "css_noise_snippet": "/* Add to index.css */\n.noise-overlay{position:fixed;inset:0;pointer-events:none;z-index:-1;opacity:var(--bg-noise-opacity,0.06);background-image:url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='160' height='160' filter='url(%23n)' opacity='.35'/%3E%3C/svg%3E\");mix-blend-mode:overlay;}"
    }
  },
  "references": {
    "inspiration_urls": [
      "https://vercel.com/templates/ai",
      "https://muz.li/inspiration/dark-mode/",
      "https://saaspo.com/style/dark-mode",
      "https://webflow.com/blog/saas-website-design-examples"
    ]
  },
  "general_ui_ux_design_guidelines_appendix": "<General UI UX Design Guidelines>  \n    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms\n    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text\n   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json\n\n **GRADIENT RESTRICTION RULE**\nNEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc\nNEVER use dark gradients for logo, testimonial, footer etc\nNEVER let gradients cover more than 20% of the viewport.\nNEVER apply gradients to text-heavy content or reading areas.\nNEVER use gradients on small UI elements (<100px width).\nNEVER stack multiple gradient layers in the same viewport.\n\n**ENFORCEMENT RULE:**\n    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors\n\n**How and where to use:**\n   • Section backgrounds (not content backgrounds)\n   • Hero section header content. Eg: dark to light to dark color\n   • Decorative overlays and accent elements only\n   • Hero section with 2-3 mild color\n   • Gradients creation can be done for any angle say horizontal, vertical or diagonal\n\n- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**\n\n</Font Guidelines>\n\n- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. \n   \n- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.\n\n- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.\n   \n- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly\n    Eg: - if it implies playful/energetic, choose a colorful scheme\n           - if it implies monochrome/minimal, choose a black–white/neutral scheme\n\n**Component Reuse:**\n\t- Prioritize using pre-existing components from src/components/ui when applicable\n\t- Create new components that match the style and conventions of existing components when needed\n\t- Examine existing components to understand the project's component patterns before creating new ones\n\n**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component\n\n**Best Practices:**\n\t- Use Shadcn/UI as the primary component library for consistency and accessibility\n\t- Import path: ./components/[component-name]\n\n**Export Conventions:**\n\t- Components MUST use named exports (export const ComponentName = ...)\n\t- Pages MUST use default exports (export default function PageName() {...})\n\n**Toasts:**\n  - Use `sonner` for toasts\"\n  - Sonner component are located in `/app/src/components/ui/sonner.tsx`\n\nUse 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.\n</General UI UX Design Guidelines>"
}
