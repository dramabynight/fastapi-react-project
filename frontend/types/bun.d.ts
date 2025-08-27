// Minimal Bun ambient declarations for type-checking server.ts
// Avoids bundling full bun-types to prevent conflicts with Vite types.

declare const Bun: {
  serve(options: {
    hostname?: string;
    port?: number;
    fetch: (req: Request) => Promise<Response> | Response;
  }): unknown;
};
