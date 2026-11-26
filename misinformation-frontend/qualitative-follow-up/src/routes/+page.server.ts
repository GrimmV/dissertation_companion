import { randomUUID } from 'node:crypto';
import { fail, redirect } from '@sveltejs/kit';
import { usernames } from '$lib/services/usernames';
import type { Actions, PageServerLoad } from './$types';

const participantCookie = 'misinformation_qualitative_user';
const sessionCookie = 'misinformation_qualitative_session';

export const load: PageServerLoad = ({ cookies }) => {
	const username = cookies.get(participantCookie);
	const session = cookies.get(sessionCookie);
	return { interview: username && session && usernames.includes(username) ? { username, session } : null };
};

export const actions: Actions = {
	start: async ({ request, cookies, url }) => {
		const value = (await request.formData()).get('username');
		const username = typeof value === 'string' ? value.trim() : '';
		if (!usernames.includes(username)) {
			return fail(400, { wrongUsername: true, username });
		}
		const options = {
			path: '/', httpOnly: true, sameSite: 'lax' as const,
			secure: url.protocol === 'https:', maxAge: 60 * 60 * 24
		};
		cookies.set(participantCookie, username, options);
		cookies.set(sessionCookie, randomUUID(), options);
		redirect(303, '/');
	},
	restart: ({ cookies }) => {
		cookies.delete(participantCookie, { path: '/' });
		cookies.delete(sessionCookie, { path: '/' });
		redirect(303, '/');
	}
};
