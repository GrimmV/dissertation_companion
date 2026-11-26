import { env } from '$env/dynamic/private';

export const usernames = (env.STUDY_USERNAMES ?? '').split(',').map(name => name.trim()).filter(Boolean);
