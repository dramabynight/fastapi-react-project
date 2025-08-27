set shell := ['/bin/zsh', '-eu', '-c']
set export := true

default: help

help:
    @just --list

# Proxy just recipes to backend

dev:
    (cd backend && just dev)

serve:
    (cd backend && just serve)

dev-check:
    (cd backend && just dev-check)

test:
    (cd backend && just test)

test-file FILE:
    (cd backend && just test-file {{FILE}})

lint:
    (cd backend && just lint)

format:
    (cd backend && just format)

quality:
    (cd backend && just quality)

docker-up:
    docker compose up -d --build

docker-down:
    docker compose down -v

# --- Frontend ---

lighthouse:
    (cd frontend && just lighthouse)

# Start frontend dev server (Vite)
dev-frontend:
    (cd frontend && bun run dev)

# Build frontend for production
build-frontend:
    (cd frontend && bun run build)

# Preview built frontend locally
preview-frontend:
    (cd frontend && bun run preview)

# --- Friendly aliases (short & intuitive) ---

# Backend dev (hot reload)
backend:
    (cd backend && just dev)

# Backend prod-like
backend-serve:
    (cd backend && just serve)

# Frontend dev (Vite)
frontend:
    (cd frontend && bun run dev)

# Frontend build & preview
frontend-build:
    (cd frontend && bun run build)

frontend-preview:
    (cd frontend && bun run preview)
