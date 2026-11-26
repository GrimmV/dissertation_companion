import { redirect } from '@sveltejs/kit';
import type { LayoutServerLoad } from './$types';

export const load: LayoutServerLoad = ({ locals, url }) => {
	if (!locals.user && url.pathname !== '/' && url.pathname !== '/login') redirect(303, '/login');
	return { user: locals.user };
};
