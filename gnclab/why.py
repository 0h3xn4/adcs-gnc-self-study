"""Why spaced, mixed and difficult practice helps (DID-18): ``gnclab why``.

REVIEW (DID-18): text draft of 2026-12-18; check the claims against the cited
papers before release. The same text is in docs/getting-started.md and in the
phone app (gnclab-lectures site/js/practice.js).
"""

TITLE = "Why reviews come back later, and why they feel hard"

POINTS = [
    "Spaced practice: you remember longer when you practise a topic again after a gap than "
    "when you practise it the same amount in one sitting (Cepeda et al., 2006).",
    "Testing: to recall an answer yourself and then check it helps memory more than to read "
    "the text again (Roediger and Karpicke, 2006; Dunlosky et al., 2013).",
    "Mixed review: problems from different lessons in one session make you choose the method "
    "yourself, as in an exam (Rohrer and Taylor, 2007).",
    "Hard is useful: gaps, recall and mixing feel slower, but they often give better results "
    "later. Bjork (1994) calls them desirable difficulties.",
]

REFERENCES = [
    "N. J. Cepeda, H. Pashler, E. Vul, J. T. Wixted, D. Rohrer: Distributed practice in verbal "
    "recall tasks. Psychological Bulletin 132(3), 2006, 354-380.",
    "H. L. Roediger, J. D. Karpicke: Test-enhanced learning. Psychological Science 17(3), "
    "2006, 249-255.",
    "J. Dunlosky, K. A. Rawson, E. J. Marsh, M. J. Nathan, D. T. Willingham: Improving "
    "students' learning with effective learning techniques. Psychological Science in the "
    "Public Interest 14(1), 2013, 4-58.",
    "D. Rohrer, K. Taylor: The shuffling of mathematics problems improves learning. "
    "Instructional Science 35, 2007, 481-498.",
    "R. A. Bjork: Memory and metamemory considerations in the training of human beings. In "
    "J. Metcalfe, A. Shimamura (eds.): Metacognition, MIT Press, 1994, 185-205.",
]


def text() -> str:
    lines = [TITLE, ""] + [f"- {p}" for p in POINTS] + ["", "References:"]
    lines += [f"  {r}" for r in REFERENCES]
    return "\n".join(lines)
