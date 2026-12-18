"""Skill assessment quiz question bank."""

from __future__ import annotations

QUIZ_BANK: dict[str, list[dict[str, object]]] = {
    "Python": [
        {
            "question": "Which data structure in Python is ordered and immutable?",
            "options": ["List", "Tuple", "Set", "Dictionary"],
            "answer": 1,
            "explanation": "Tuples preserve order and cannot be modified after creation.",
        },
        {
            "question": "What does a Python virtual environment (.venv) primarily isolate?",
            "options": ["Operating system kernel", "Project dependencies & packages", "Browser cookies", "CPU threads"],
            "answer": 1,
            "explanation": "Virtual environments keep each project's installed packages isolated.",
        },
    ],
    "SQL": [
        {
            "question": "Which SQL clause filters grouped aggregate results?",
            "options": ["WHERE", "ORDER BY", "HAVING", "DISTINCT"],
            "answer": 2,
            "explanation": "WHERE filters rows before grouping; HAVING filters groups after GROUP BY.",
        },
        {
            "question": "Which JOIN returns all rows from the left table and matched rows from the right?",
            "options": ["INNER JOIN", "LEFT JOIN", "RIGHT JOIN", "CROSS JOIN"],
            "answer": 1,
            "explanation": "LEFT JOIN keeps every row from the left table, filling unmatched right columns with NULL.",
        },
    ],
    "JavaScript": [
        {
            "question": "Which keyword declares a block-scoped variable that cannot be reassigned?",
            "options": ["var", "let", "const", "static"],
            "answer": 2,
            "explanation": "`const` creates a block-scoped binding that cannot be reassigned.",
        },
        {
            "question": "What does `Array.prototype.map()` return?",
            "options": ["A single accumulated value", "A new transformed array", "The original mutated array", "A boolean"],
            "answer": 1,
            "explanation": "`map()` always returns a new array containing the transformed elements.",
        },
    ],
    "React": [
        {
            "question": "Which hook manages local component state in a functional React component?",
            "options": ["useEffect", "useState", "useRef", "useMemo"],
            "answer": 1,
            "explanation": "`useState` adds reactive state to functional components.",
        },
    ],
    "HTML": [
        {
            "question": "Which HTML element is best suited for main navigation links?",
            "options": ["<div>", "<nav>", "<section>", "<span>"],
            "answer": 1,
            "explanation": "`<nav>` provides semantic meaning for screen readers and accessibility tools.",
        },
    ],
    "CSS": [
        {
            "question": "Which CSS layout model is best suited for two-dimensional rows AND columns?",
            "options": ["Flexbox", "CSS Grid", "Float", "Inline-block"],
            "answer": 1,
            "explanation": "CSS Grid excels at two-dimensional layouts; Flexbox is primarily one-dimensional.",
        },
    ],
    "Git": [
        {
            "question": "Which command creates a new branch and switches to it immediately?",
            "options": ["git branch new", "git checkout -b new", "git merge new", "git init new"],
            "answer": 1,
            "explanation": "`git checkout -b <branch>` (or `git switch -c <branch>`) creates and activates the branch.",
        },
    ],
    "REST API": [
        {
            "question": "Which HTTP status code indicates a resource was successfully created?",
            "options": ["200 OK", "201 Created", "301 Moved", "404 Not Found"],
            "answer": 1,
            "explanation": "201 Created specifically signals successful creation of a new resource.",
        },
    ],
    "Docker": [
        {
            "question": "What file defines the instructions to build a Docker image?",
            "options": ["docker-compose.yml", "Dockerfile", "package.json", "requirements.txt"],
            "answer": 1,
            "explanation": "A `Dockerfile` contains step-by-step instructions to build an image.",
        },
    ],
    "AWS": [
        {
            "question": "Which AWS service is designed for scalable object storage?",
            "options": ["Amazon EC2", "Amazon S3", "Amazon RDS", "AWS IAM"],
            "answer": 1,
            "explanation": "Amazon S3 (Simple Storage Service) stores objects such as files, backups, and assets.",
        },
    ],
    "Machine Learning": [
        {
            "question": "What is it called when a model performs great on training data but poorly on unseen data?",
            "options": ["Underfitting", "Overfitting", "Normalization", "Tokenization"],
            "answer": 1,
            "explanation": "Overfitting happens when a model memorizes training noise rather than generalizing.",
        },
    ],
    "Linux": [
        {
            "question": "Which command displays the current working directory in Linux?",
            "options": ["ls", "pwd", "cd", "cat"],
            "answer": 1,
            "explanation": "`pwd` prints the absolute path of your current directory.",
        },
    ],
    "Figma": [
        {
            "question": "Which Figma feature lets elements resize automatically as text or content changes?",
            "options": ["Constraints", "Auto Layout", "Slice", "Mask"],
            "answer": 1,
            "explanation": "Auto Layout dynamically arranges and resizes frames based on content.",
        },
    ],
    "Excel": [
        {
            "question": "Which Excel tool quickly summarizes large tables by grouping and aggregating values?",
            "options": ["PivotTable", "Spell Check", "Freeze Panes", "Data Validation"],
            "answer": 0,
            "explanation": "PivotTables aggregate, group, and slice large datasets without complex formulas.",
        },
    ],
    "Security": [
        {
            "question": "What is the principle of giving users only the permissions they truly need?",
            "options": ["Defense in Depth", "Least Privilege", "Zero Day", "Social Engineering"],
            "answer": 1,
            "explanation": "Least privilege minimizes blast radius by restricting access to required resources only.",
        },
    ],
    "TypeScript": [
        {
            "question": "When does TypeScript perform its type checking?",
            "options": ["At runtime in the browser", "At compile time", "Only inside CSS", "Never"],
            "answer": 1,
            "explanation": "TypeScript catches type errors at compile time before JavaScript runs.",
        },
    ],
    "Node.js": [
        {
            "question": "What engine executes JavaScript in Node.js?",
            "options": ["SpiderMonkey", "V8", "WebKit", "JVM"],
            "answer": 1,
            "explanation": "Node.js is built on Chrome's V8 JavaScript engine.",
        },
    ],
    "Statistics": [
        {
            "question": "Which measure of central tendency is least affected by extreme outliers?",
            "options": ["Mean", "Median", "Range", "Variance"],
            "answer": 1,
            "explanation": "The median uses the middle value, making it robust against extreme outliers.",
        },
    ],
    "Kubernetes": [
        {
            "question": "What is the smallest deployable unit in Kubernetes?",
            "options": ["Node", "Cluster", "Pod", "Namespace"],
            "answer": 2,
            "explanation": "A Pod wraps one or more tightly coupled containers in Kubernetes.",
        },
    ],
}

GENERAL_QUESTIONS: list[dict[str, object]] = [
    {
        "skill": "Resume & ATS",
        "question": "Which bullet point is strongest for an ATS-friendly resume?",
        "options": [
            "Worked on backend APIs.",
            "Built 4 Flask REST APIs reducing response latency by 35% for 2,000+ users.",
            "Helped team with coding tasks daily.",
            "Responsible for database stuff.",
        ],
        "answer": 1,
        "explanation": "Action verb + specific technology + measurable impact scores highest with recruiters and ATS.",
    },
    {
        "skill": "Career Readiness",
        "question": "What is the best first step after identifying 4 missing skills for a role?",
        "options": [
            "Ignore them and apply blindly",
            "Learn them all in a single night",
            "Prioritize core skills, follow structured tutorials, and build one small project per skill",
            "Copy keywords without learning them",
        ],
        "answer": 2,
        "explanation": "Focused practice with tangible projects proves skill mastery during interviews.",
    },
]


def build_quiz(skills: list[str], limit: int = 8) -> list[dict[str, object]]:
    """Build a tailored quiz prioritizing the requested skills."""
    selected: list[dict[str, object]] = []
    seen: set[str] = set()

    for skill in skills:
        for q in QUIZ_BANK.get(skill, []):
            q_text = str(q["question"])
            if q_text not in seen:
                seen.add(q_text)
                selected.append({"skill": skill, **q})
                if len(selected) >= limit:
                    return selected

    # Fill remaining slots from the general bank and core skills
    for skill, qs in QUIZ_BANK.items():
        if len(selected) >= limit:
            break
        for q in qs:
            q_text = str(q["question"])
            if q_text not in seen:
                seen.add(q_text)
                selected.append({"skill": skill, **q})
                break

    for q in GENERAL_QUESTIONS:
        if len(selected) >= limit:
            break
        q_text = str(q["question"])
        if q_text not in seen:
            seen.add(q_text)
            selected.append(dict(q))

    # Use remaining questions once every topic has had a chance.
    if len(selected) < limit:
        for skill, questions in QUIZ_BANK.items():
            for question in questions:
                text = str(question["question"])
                if text not in seen:
                    seen.add(text)
                    selected.append({"skill": skill, **question})
                    if len(selected) == limit:
                        return selected
    return selected[:limit]
