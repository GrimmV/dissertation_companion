// See https://svelte.dev/docs/kit/types#app.d.ts
// for information about these interfaces
declare global {
	namespace App {
		// interface Error {}
		interface Locals {
			user: { username: string; session: string } | null;
		}
		interface PageData {
			user: { username: string; session: string } | null;
		}
		// interface PageState {}
		// interface Platform {}
	}
}

export {};
