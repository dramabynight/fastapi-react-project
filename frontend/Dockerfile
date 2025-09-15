# Stage 1: Build with Bun
FROM oven/bun:1.2.22 AS base
WORKDIR /app

# Install deps
COPY package.json bun.lockb* ./
RUN bun install --frozen-lockfile || bun install

# Copy minimal SSR server
COPY server.ts ./

EXPOSE 3000 8080
CMD ["bun", "server.ts"]
