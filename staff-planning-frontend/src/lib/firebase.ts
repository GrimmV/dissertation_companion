import { env } from "$env/dynamic/public";

type ClickEvent = Record<string, unknown> & {
  username: string;
};

export default function uploadClicks(click: ClickEvent) {
  const base = env.PUBLIC_FIREBASE_DATABASE_URL;
  if (!base) return;
  const payload = {
    ...click,
    datetime: new Date(),
  };

  const requestOptions: RequestInit = {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
    redirect: "follow",
  };

  return fetch(`${base.replace(/\/$/, '')}/${encodeURIComponent(click.username)}.json`, requestOptions)
    .then((response) => response.json())
    .catch((error) => console.log("error", error));
}
