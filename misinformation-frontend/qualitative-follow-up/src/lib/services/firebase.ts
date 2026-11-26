import { PUBLIC_FIREBASE_DATABASE_URL } from '$env/static/public';

export default function uploadClicks(click: any) {
    const destination = PUBLIC_FIREBASE_DATABASE_URL.trim().replace(/\/+$/, '');
    if (!destination) return Promise.resolve();
    const person = encodeURIComponent(click.username);
    return fetch(destination + '/' + person + '.json', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...click, datetime: new Date() })
    })
    .then(response => response.json())
    .catch(error => console.log('error', error));
}
