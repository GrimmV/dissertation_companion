import { env } from '$env/dynamic/public';

export function backendUrl(path: string): URL {
  return new URL(path, env.PUBLIC_API_URL || 'http://127.0.0.1:8080');
}
