import type { Handle } from '@sveltejs/kit';

export const handle: Handle = async ({ event, resolve }) => {
	const username = event.cookies.get('misinformation_quantitative_user');

	const session = event.cookies.get('misinformation_quantitative_session');
	event.locals.user = username && session ? { username, session } : null;

	return resolve(event);
};
