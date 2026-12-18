# ============================================================
#  config.py
# ============================================================

DB_PATH = "chatbot.db"

MODELS = ["qwen2.5:0.5b", "gemma3", "llama3", "mistral"]

AVATARS = {"user": "🧑", "assistant": "🤖"}

THEMES = {
    "dark": {
        "bg":            "linear-gradient(135deg, #0d0d1a 0%, #0a0a14 100%)",
        "sidebar_bg":    "#0f0f1e",
        "card_bg":       "#1a1a2e",
        "border":        "#2a2a4a",
        "text":          "#e2e8f0",
        "sub":           "#7c85a8",
        "accent":        "#7c3aed",
        "accent_hover":  "#6d28d9",
        "accent_glow":   "#7c3aed44",
        "user_bubble":   "#1e1b4b",
        "assist_bubble": "#13131f",
        "badge_bg":      "#1a1a2e",
        "badge_text":    "#a78bfa",
        "success":       "#10b981",
        "meta":          "#4a5280",
    },
    "light": {
        "bg":            "linear-gradient(135deg, #f0f4ff 0%, #e8eeff 100%)",
        "sidebar_bg":    "#f8f9ff",
        "card_bg":       "#ffffff",
        "border":        "#dde1f5",
        "text":          "#1e1b4b",
        "sub":           "#6b7280",
        "accent":        "#7c3aed",
        "accent_hover":  "#6d28d9",
        "accent_glow":   "#7c3aed33",
        "user_bubble":   "#ede9fe",
        "assist_bubble": "#ffffff",
        "badge_bg":      "#ede9fe",
        "badge_text":    "#7c3aed",
        "success":       "#059669",
        "meta":          "#9ca3af",
    },
}
