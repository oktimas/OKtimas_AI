"""Web-Dev Kit — covers react/next/vue/svelte/tailwind/shadcn/express/nest
(Wave-6C cluster, house-pattern adapters).

For each framework: scaffold commands, cheatsheet knowledge, best-practice
checklists. Offline-safe; no network required to answer questions.
Credits: patterns inspired by the respective repos (MIT).
"""
from __future__ import annotations

RECIPES = {
    "react": {
        "scaffold": "npx create-react-app@latest myapp  # or: npm create vite@latest -- --template react",
        "best": ["functional components + hooks", "key prop on lists",
                 "memo for expensive renders", "React Query for server state"],
        "files": {"App.jsx": "export default function App(){return <h1>OKTIMAS</h1>}"},
    },
    "next": {
        "scaffold": "npx create-next-app@latest myapp --ts --app",
        "best": ["app router > pages router", "server components by default",
                 "use 'use client' only when needed", "ISR for content pages"],
        "files": {"app/page.tsx": "export default function Page(){return <main>OKTIMAS</main>}"},
    },
    "vue": {
        "scaffold": "npm create vue@latest myapp",
        "best": ["<script setup> SFCs", "computed over watch where possible",
                 "Pinia for state"],
        "files": {},
    },
    "svelte": {
        "scaffold": "npm create svelte@latest myapp",
        "best": ["runes ($state, $derived)", "stores sparingly", "SvelteKit for routes"],
        "files": {},
    },
    "tailwind": {
        "scaffold": "npm install -D tailwindcss @tailwindcss/vite",
        "best": ["design tokens in config", "component classes via @apply sparingly"],
        "files": {},
    },
    "shadcn": {
        "scaffold": "npx shadcn@latest init && npx shadcn@latest add button",
        "best": ["copy-own components (not npm dep)", "cva for variants"],
        "files": {},
    },
    "express": {
        "scaffold": "npm init -y && npm i express",
        "best": ["router modules", "error middleware last", "helmet for security"],
        "files": {"server.js": ("const e=require('express');const a=e();"
                                "a.get('/',(q,s)=>s.json({ok:1}));"
                                "a.listen(3000,()=>console.log('up'))")},
    },
    "nest": {
        "scaffold": "npm i -g @nestjs/cli && nest new myapp",
        "best": ["modules per domain", "DTO + class-validator", "guards for auth"],
        "files": {},
    },
}


def list_frameworks():
    return sorted(RECIPES)


def recipe(name: str):
    r = RECIPES.get(name.lower())
    if not r:
        return f"❌ Unknown framework '{name}'. Have: {', '.join(list_frameworks())}"
    out = [f"⚡ {name.upper()} recipe"]
    out.append("Scaffold: " + r["scaffold"])
    out.append("Best practices:")
    out += ["  • " + b for b in r["best"]]
    for fn, code in r["files"].items():
        out.append(f"\n--- {fn} ---\n{code}")
    return "\n".join(out)


def scaffold_plan(name: str, project: str = "myapp") -> str:
    """Return a step-by-step local scaffold plan (no network executed)."""
    r = RECIPES.get(name.lower())
    if not r:
        return recipe(name)
    return (f"1. cd <workspace>\n2. {r['scaffold'].split('  #')[0]}\n"
            f"3. cd {project} && npm run dev\n"
            f"4. Follow best practices:\n" +
            "\n".join("   - " + b for b in r["best"]))


if __name__ == "__main__":
    import sys
    print(recipe(sys.argv[1]) if len(sys.argv) > 1
          else "Frameworks: " + ", ".join(list_frameworks()))
