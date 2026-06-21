{
  "app": {
    "name": "Nive AI",
    "brand_attributes": [
      "professional",
      "calm-confident",
      "developer-friendly",
      "fast/streaming-first",
      "minimal but premium"
    ],
    "visual_style": {
      "primary_style": "Modern dark-mode SaaS with Swiss-style hierarchy + subtle glass surfaces",
      "layout_principles": [
        "ChatGPT-like left rail with strong information hierarchy",
        "Bento-like header controls (model, theme, profile) without clutter",
        "Message area optimized for long reading + code blocks",
        "Accents are teal/ocean-green only; no purple"
      ],
      "default_theme": "dark"
    }
  },

  "typography": {
    "font_pairing": {
      "display": {
        "family": "Space Grotesk",
        "usage": ["app name", "page titles", "conversation title", "section headers"],
        "weights": [500, 600, 700]
      },
      "body": {
        "family": "Figtree",
        "usage": ["chat messages", "forms", "settings", "helper text"],
        "weights": [400, 500, 600]
      },
      "mono": {
        "family": "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace",
        "usage": ["inline code", "code blocks", "token counts", "timestamps"],
        "weights": [400, 500]
      }
    },
    "implementation_notes": {
      "google_fonts": [
        "https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=Figtree:wght@400;500;600;700&display=swap"
      ],
      "css": {
        "body": "font-family: var(--font-body);",
        "headings": "font-family: var(--font-display);"
      }
    },
    "type_scale_tailwind": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight",
      "h2": "text-base md:text-lg font-medium text-muted-foreground",
      "body": "text-sm md:text-base leading-relaxed",
      "small": "text-xs text-muted-foreground"
    }
  },

  "color_system": {
    "notes": [
      "Dark mode is default; light mode is a true alternate (not inverted).",
      "No purple anywhere (especially not in gradients).",
      "Use teal/ocean-green as the only chroma accent; everything else is neutral/cool gray.",
      "Gradients are decorative only and must stay under 20% viewport coverage."
    ],
    "design_tokens_css_variables": {
      "add_to": "/app/frontend/src/index.css",
      "tokens": {
        "--font-display": "'Space Grotesk', system-ui, -apple-system, Segoe UI, Roboto, sans-serif",
        "--font-body": "'Figtree', system-ui, -apple-system, Segoe UI, Roboto, sans-serif",

        "--radius": "0.75rem",
        "--radius-lg": "1rem",

        "--shadow-soft": "0 10px 30px rgba(0,0,0,0.35)",
        "--shadow-float": "0 18px 60px rgba(0,0,0,0.45)",

        "--bg-noise-opacity": "0.06",

        "--nive-teal": "165 72% 45%",
        "--nive-teal-2": "173 62% 44%",
        "--nive-mint": "168 70% 78%",

        "--nive-ink": "215 28% 7%",
        "--nive-ink-2": "215 26% 10%",
        "--nive-surface": "215 24% 12%",
        "--nive-surface-2": "215 22% 15%",
        "--nive-border": "215 18% 22%",
        "--nive-text": "210 25% 96%",
        "--nive-text-muted": "215 14% 72%",
        "--nive-text-faint": "215 12% 58%",

        "--success": "165 72% 45%",
        "--warning": "38 92% 55%",
        "--danger": "0 72% 55%",
        "--info": "195 90% 55%"
      },
      "shadcn_mapping_dark": {
        "--background": "var(--nive-ink)",
        "--foreground": "var(--nive-text)",
        "--card": "var(--nive-surface)",
        "--card-foreground": "var(--nive-text)",
        "--popover": "var(--nive-surface)",
        "--popover-foreground": "var(--nive-text)",
        "--primary": "var(--nive-teal)",
        "--primary-foreground": "215 28% 7%",
        "--secondary": "var(--nive-surface-2)",
        "--secondary-foreground": "var(--nive-text)",
        "--muted": "var(--nive-surface-2)",
        "--muted-foreground": "var(--nive-text-muted)",
        "--accent": "var(--nive-surface-2)",
        "--accent-foreground": "var(--nive-text)",
        "--border": "var(--nive-border)",
        "--input": "var(--nive-border)",
        "--ring": "var(--nive-mint)"
      },
      "shadcn_mapping_light": {
        "--background": "210 40% 98%",
        "--foreground": "215 28% 12%",
        "--card": "0 0% 100%",
        "--card-foreground": "215 28% 12%",
        "--popover": "0 0% 100%",
        "--popover-foreground": "215 28% 12%",
        "--primary": "165 72% 35%",
        "--primary-foreground": "0 0% 100%",
        "--secondary": "210 30% 96%",
        "--secondary-foreground": "215 28% 12%",
        "--muted": "210 30% 96%",
        "--muted-foreground": "215 12% 40%",
        "--accent": "210 30% 96%",
        "--accent-foreground": "215 28% 12%",
        "--border": "215 16% 86%",
        "--input": "215 16% 86%",
        "--ring": "165 72% 35%"
      }
    },
    "allowed_gradients": {
      "usage": [
        "Hero/login background only (decorative)",
        "Very subtle sidebar top glow (decorative)",
        "Large empty-state illustration backdrop"
      ],
      "tailwind_examples": [
        "bg-[radial-gradient(900px_circle_at_20%_0%,hsla(var(--nive-teal)/0.18),transparent_55%),radial-gradient(700px_circle_at_90%_10%,hsla(var(--info)/0.12),transparent_50%)]",
        "bg-[radial-gradient(700px_circle_at_30%_0%,rgba(31,191,142,0.18),transparent_55%)]"
      ]
    }
  },

  "layout_and_grid": {
    "app_shell": {
      "desktop": {
        "grid": "grid grid-cols-[320px_1fr]",
        "sidebar_width": "w-[320px]",
        "chat_max_width": "max-w-3xl",
        "gutter": "px-4 md:px-6",
        "message_vertical_rhythm": "space-y-6"
      },
      "mobile": {
        "pattern": "Sidebar becomes Sheet/Drawer; header stays sticky; composer fixed to bottom",
        "sidebar": "use shadcn Sheet or Drawer",
        "chat": "messages full width with comfortable padding"
      }
    },
    "reading_width": {
      "rule": "Keep assistant/user message content within max-w-3xl for readability; code blocks can overflow horizontally inside ScrollArea.",
      "tailwind": "mx-auto w-full max-w-3xl"
    }
  },

  "components": {
    "component_path": {
      "shadcn_primary": "/app/frontend/src/components/ui/",
      "use_these": {
        "buttons": "button.jsx",
        "inputs": "input.jsx",
        "textarea": "textarea.jsx",
        "select": "select.jsx",
        "dropdown": "dropdown-menu.jsx",
        "collapsible": "collapsible.jsx",
        "sheet_drawer": "sheet.jsx / drawer.jsx",
        "scroll": "scroll-area.jsx",
        "resizable": "resizable.jsx (desktop sidebar resize optional)",
        "tabs": "tabs.jsx (settings modal)",
        "dialog": "dialog.jsx (profile/settings)",
        "tooltip": "tooltip.jsx",
        "switch": "switch.jsx (theme toggle)",
        "avatar": "avatar.jsx",
        "badge": "badge.jsx",
        "separator": "separator.jsx",
        "skeleton": "skeleton.jsx (streaming placeholders)",
        "sonner_toast": "sonner.jsx"
      }
    },

    "page_level": {
      "auth_pages": {
        "layout": "Split layout on desktop: left brand panel (subtle gradient + noise), right auth card. On mobile: single centered card with brand header.",
        "use": ["Card", "Input", "Button", "Separator"],
        "data_testids": [
          "login-email-input",
          "login-password-input",
          "login-submit-button",
          "register-email-input",
          "register-password-input",
          "register-submit-button"
        ]
      },
      "main_chat": {
        "regions": {
          "sidebar": [
            "Top: Nive AI wordmark + collapse button",
            "New chat button",
            "Conversation search (Command optional)",
            "Conversation list (ScrollArea)",
            "Bottom: Settings/Profile + logout"
          ],
          "header": [
            "Model selector (Select)",
            "Upload button",
            "Theme toggle (Switch)",
            "Profile menu (DropdownMenu)"
          ],
          "messages": [
            "User bubble (right aligned)",
            "Assistant bubble (left aligned) with tools row",
            "Thinking block (Collapsible) inside assistant bubble"
          ],
          "composer": [
            "Textarea autosize",
            "Attach file/image",
            "Send button",
            "Streaming stop button (optional)"
          ]
        }
      }
    },

    "chat_message_design": {
      "bubbles": {
        "user": {
          "surface": "bg-secondary/70 border border-border",
          "accent": "thin left border in teal is NOT used for user; keep neutral",
          "tailwind": "ml-auto max-w-[92%] md:max-w-[78%] rounded-2xl px-4 py-3 bg-secondary/70 border border-border"
        },
        "assistant": {
          "surface": "bg-card border border-border",
          "accent": "1px teal hairline on the left for assistant only",
          "tailwind": "mr-auto max-w-[92%] md:max-w-[78%] rounded-2xl px-4 py-3 bg-card border border-border relative before:absolute before:left-0 before:top-3 before:bottom-3 before:w-px before:bg-[hsl(var(--nive-teal))]"
        }
      },
      "meta_row": {
        "content": "Model friendly name + timestamp + token/latency (optional)",
        "tailwind": "flex items-center gap-2 text-xs text-muted-foreground"
      },
      "actions_row": {
        "buttons": ["Copy", "Regenerate"],
        "tailwind": "mt-2 flex items-center gap-2",
        "button_variant": "ghost",
        "data_testids": [
          "message-copy-button",
          "message-regenerate-button"
        ]
      }
    },

    "thinking_block": {
      "component": "Collapsible (shadcn)",
      "behavior": [
        "Default collapsed for long reasoning; show a 1-line preview when collapsed",
        "Label: 'Thinking' (not 'Reasoning')",
        "Chevron rotates on open",
        "Inside uses smaller text + muted surface"
      ],
      "tailwind": {
        "trigger": "mt-3 inline-flex items-center gap-2 text-xs text-muted-foreground hover:text-foreground transition-colors",
        "panel": "mt-2 rounded-xl border border-border bg-secondary/40 px-3 py-2 text-xs leading-relaxed text-muted-foreground"
      },
      "data_testids": {
        "trigger": "thinking-collapsible-trigger",
        "content": "thinking-collapsible-content"
      }
    },

    "model_selector": {
      "component": "Select (shadcn)",
      "placement": "Top header, left side; on mobile it moves into a Sheet header.",
      "friendly_names": ["Ultra", "Pro", "Balanced", "Compact", "Fast"],
      "tailwind": {
        "trigger": "w-[180px] md:w-[220px]",
        "badge": "ml-2"
      },
      "data_testids": {
        "select": "model-select",
        "option_prefix": "model-option-"
      }
    },

    "sidebar_conversations": {
      "component": "ScrollArea + Button/DropdownMenu",
      "item_design": {
        "tailwind": "group flex w-full items-center justify-between gap-2 rounded-xl px-3 py-2 text-sm hover:bg-secondary/60 transition-colors",
        "active": "bg-secondary/80 border border-border",
        "title": "truncate",
        "kebab_menu": "DropdownMenu (rename/delete) appears on hover"
      },
      "data_testids": {
        "new_chat": "sidebar-new-chat-button",
        "conversation_item_prefix": "conversation-item-",
        "conversation_menu_prefix": "conversation-menu-",
        "sidebar_toggle": "sidebar-collapse-button"
      }
    },

    "file_image_upload": {
      "component": "Button + hidden input[type=file] + Tooltip",
      "behavior": [
        "Show selected file chips above composer (Badge)",
        "Image preview uses AspectRatio inside a small Card",
        "Upload button disabled while streaming"
      ],
      "data_testids": {
        "upload_button": "composer-upload-button",
        "file_input": "composer-file-input",
        "attachment_chip_prefix": "attachment-chip-"
      }
    },

    "markdown_and_code": {
      "rules": [
        "Use readable line-height and spacing; avoid dense markdown.",
        "Code blocks must have horizontal scroll and a copy button.",
        "Inline code uses subtle background and border."
      ],
      "tailwind": {
        "prose_wrapper": "prose prose-invert max-w-none prose-p:leading-relaxed prose-pre:bg-[hsl(var(--nive-ink-2))] prose-pre:border prose-pre:border-border prose-pre:rounded-xl prose-pre:shadow-none",
        "inline_code": "rounded-md bg-secondary/60 px-1.5 py-0.5 text-[0.9em] border border-border"
      },
      "data_testids": {
        "codeblock_copy": "codeblock-copy-button"
      }
    },

    "theme_toggle": {
      "component": "Switch (shadcn)",
      "behavior": [
        "Dark is default; toggle persists in localStorage",
        "Use tooltip labels 'Dark'/'Light'",
        "Animate thumb only (no transition: all)"
      ],
      "data_testids": {
        "toggle": "theme-toggle-switch"
      }
    },

    "toasts": {
      "component": "sonner",
      "use_cases": [
        "Copied to clipboard",
        "Upload failed",
        "Auth errors",
        "Model switched"
      ],
      "data_testids": {
        "toast_region": "toast-region"
      }
    }
  },

  "motion_and_microinteractions": {
    "principles": [
      "Fast, subtle, and purposeful (chat is real-time).",
      "Prefer opacity + translateY(2-6px) entrance for new messages.",
      "Hover states: color/opacity only; avoid layout shift.",
      "Respect prefers-reduced-motion."
    ],
    "recommended_library": {
      "name": "framer-motion",
      "install": "npm i framer-motion",
      "usage": [
        "Animate message entry",
        "Chevron rotation for Thinking collapsible",
        "Sidebar open/close on mobile Sheet"
      ]
    },
    "motion_specs": {
      "durations": {
        "fast": "120ms",
        "base": "180ms",
        "slow": "240ms"
      },
      "easing": {
        "standard": "cubic-bezier(0.2, 0.8, 0.2, 1)",
        "snappy": "cubic-bezier(0.2, 0.9, 0.2, 1)"
      },
      "tailwind_examples": [
        "transition-colors duration-150",
        "motion-safe:animate-in motion-safe:fade-in motion-safe:slide-in-from-bottom-1"
      ]
    }
  },

  "accessibility": {
    "requirements": [
      "WCAG AA contrast for text and interactive controls.",
      "Visible focus ring on all interactive elements (ring uses --ring token).",
      "Keyboard navigation: sidebar list, model select, message actions.",
      "ARIA labels for icon-only buttons (copy, regenerate, upload, collapse).",
      "Respect prefers-reduced-motion."
    ],
    "focus_styles": {
      "tailwind": "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[hsl(var(--ring))] focus-visible:ring-offset-2 focus-visible:ring-offset-background"
    }
  },

  "images": {
    "image_urls": [
      {
        "category": "auth-background",
        "description": "Soft teal/mint mesh used as a subtle decorative layer behind the login/register card (apply blur + low opacity).",
        "url": "https://images.unsplash.com/photo-1654027533986-9252ac069794?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85"
      },
      {
        "category": "auth-background",
        "description": "Alternate mesh background for A/B or light mode auth page.",
        "url": "https://images.unsplash.com/photo-1660495056016-f728ce15a3f2?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85"
      },
      {
        "category": "empty-state",
        "description": "Green painted texture for empty chat state backdrop (use as faint texture, not a hero image).",
        "url": "https://images.unsplash.com/photo-1612153018787-4899c6e056d7?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85"
      }
    ]
  },

  "instructions_to_main_agent": {
    "css_and_theme": [
      "Remove any centered App defaults (do not use .App { text-align:center }).",
      "Update /app/frontend/src/index.css tokens to the Nive palette; keep shadcn variable structure.",
      "Set dark mode as default by applying class 'dark' on <html> or <body> at boot; persist toggle in localStorage.",
      "Add a subtle noise overlay using a pseudo-element on body or main shell (opacity var --bg-noise-opacity)."
    ],
    "chat_shell": [
      "Desktop: 2-column layout with left sidebar and main chat.",
      "Mobile: sidebar becomes Sheet/Drawer; composer stays sticky at bottom.",
      "Use ScrollArea for conversation list and message list; keep message list anchored to bottom.",
      "All interactive elements must include data-testid (kebab-case)."
    ],
    "reasoning_block": [
      "Implement Thinking as shadcn Collapsible inside assistant message bubble.",
      "Default collapsed; show preview line when collapsed; animate chevron rotation (framer-motion optional)."
    ],
    "markdown_code": [
      "Use markdown renderer + syntax highlighting; style with prose classes and custom pre/code tokens.",
      "Add copy button for code blocks with data-testid='codeblock-copy-button'."
    ],
    "model_branding": [
      "Never show underlying provider/model brand names in UI.",
      "Only show friendly names: Ultra/Pro/Balanced/Compact/Fast."
    ]
  },

  "general_ui_ux_design_guidelines_appendix": "<General UI UX Design Guidelines>  \n    - You must **not** apply universal transition. Eg: `transition: all`. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms\n    - You must **not** center align the app container, ie do not add `.App { text-align: center; }` in the css file. This disrupts the human natural reading flow of text\n   - NEVER: use AI assistant Emoji characters like`🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use **FontAwesome cdn** or **lucid-react** library already installed in the package.json\n\n **GRADIENT RESTRICTION RULE**\nNEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.  Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc\nNEVER use dark gradients for logo, testimonial, footer etc\nNEVER let gradients cover more than 20% of the viewport.\nNEVER apply gradients to text-heavy content or reading areas.\nNEVER use gradients on small UI elements (<100px width).\nNEVER stack multiple gradient layers in the same viewport.\n\n**ENFORCEMENT RULE:**\n    • Id gradient area exceeds 20% of viewport OR affects readability, **THEN** use solid colors\n\n**How and where to use:**\n   • Section backgrounds (not content backgrounds)\n   • Hero section header content. Eg: dark to light to dark color\n   • Decorative overlays and accent elements only\n   • Hero section with 2-3 mild color\n   • Gradients creation can be done for any angle say horizontal, vertical or diagonal\n\n- For AI chat, voice application, **do not use purple color. Use color like light green, ocean blue, peach orange etc**\n\n</Font Guidelines>\n\n- Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead. \n   \n- Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.\n\n- Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.\n   \n- Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly\n    Eg: - if it implies playful/energetic, choose a colorful scheme\n           - if it implies monochrome/minimal, choose a black–white/neutral scheme\n\n**Component Reuse:**\n\t- Prioritize using pre-existing components from src/components/ui when applicable\n\t- Create new components that match the style and conventions of existing components when needed\n\t- Examine existing components to understand the project's component patterns before creating new ones\n\n**IMPORTANT**: Do not use HTML based component like dropdown, calendar, toast etc. You **MUST** always use `/app/frontend/src/components/ui/ ` only as a primary components as these are modern and stylish component\n\n**Best Practices:**\n\t- Use Shadcn/UI as the primary component library for consistency and accessibility\n\t- Import path: ./components/[component-name]\n\n**Export Conventions:**\n\t- Components MUST use named exports (export const ComponentName = ...)\n\t- Pages MUST use default exports (export default function PageName() {...})\n\n**Toasts:**\n  - Use `sonner` for toasts\"\n  - Sonner component are located in `/app/src/components/ui/sonner.tsx`\n\nUse 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals.\n</General UI UX Design Guidelines>"
}
