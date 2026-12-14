const env = (import.meta as unknown as { env: Record<string, string | undefined> }).env

export const API_BASE: string = env.VITE_API_URL ?? 'http://127.0.0.1:8000'