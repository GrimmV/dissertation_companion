import { randomUUID } from 'node:crypto';
import { fail, redirect } from '@sveltejs/kit';
import type { Actions } from './$types';
import { usernames } from '$lib/services/usernames';

export const actions: Actions = {
	default: async ({ request, cookies, url }) => {
		const formData = await request.formData();
		const username = formData.get('username');

		if (typeof username !== 'string') {
			return fail(400, { wrongUsername: true, username: '' });
		}

		const trimmedUsername = username.trim();

		if (!usernames.includes(trimmedUsername)) {
			return fail(400, { wrongUsername: true, username: trimmedUsername });
		}

		const options = {
			path: '/',
			httpOnly: true,
			sameSite: 'lax' as const,
			secure: url.protocol === 'https:',
			maxAge: 60 * 60 * 24
		};
		cookies.set('misinformation_quantitative_user', trimmedUsername, options);
		cookies.set('misinformation_quantitative_session', randomUUID(), options);

		throw redirect(303, '/preparation');
	}
};
