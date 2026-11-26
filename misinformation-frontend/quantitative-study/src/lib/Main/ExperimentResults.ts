export interface ExperimentResults {
	totalArticles: number;
	correctDecisions: number;
	accuracy: number;
	decisions: ArticleDecision[];
}

interface ArticleDecision {
	articleId: number;
	articleTitle: string;
	userDecision: 'real' | 'fake';
	actualLabel: 'real' | 'fake';
	isCorrect: boolean;
	confidence: number;
	timeSpent: number;
	reasoning: string;
}
