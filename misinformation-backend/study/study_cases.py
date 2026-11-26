"""Posts served by the two interfaces and their saved assessment repetitions."""

QUANTITATIVE_CASES = (
    18, 22, 26, 28, 30, 31, 33, 34, 35, 55,
    57, 58, 61, 62, 64, 68, 72, 188, 189, 191,
    193, 194, 195, 196, 199, 200, 202, 230, 234, 235,
    237, 240, 241, 242, 245,
)

STUDY_CASES = {
    "quantitative": QUANTITATIVE_CASES,
    "qualitative": tuple(post for post in QUANTITATIVE_CASES if post != 35),
}
CACHE_FILE = {"quantitative": "exp-1.json", "qualitative": "exp-4.json"}
