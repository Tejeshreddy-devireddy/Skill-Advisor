"""Role skill matrices and multilingual YouTube learning resources."""

from __future__ import annotations

from urllib.parse import quote_plus

LANGUAGES: dict[str, dict[str, str]] = {
    "en": {"name": "English", "native": "English", "speech": "en-US"},
    "te": {"name": "Telugu", "native": "తెలుగు", "speech": "te-IN"},
    "hi": {"name": "Hindi", "native": "हिन्दी", "speech": "hi-IN"},
    "ta": {"name": "Tamil", "native": "தமிழ்", "speech": "ta-IN"},
    "ml": {"name": "Malayalam", "native": "മലയാളം", "speech": "ml-IN"},
    "kn": {"name": "Kannada", "native": "ಕನ್ನಡ", "speech": "kn-IN"},
}

ROLE_SKILLS: dict[str, dict[str, object]] = {
    "Full-Stack Developer": {
        "core": [
            "HTML", "CSS", "JavaScript", "React", "Node.js",
            "Python", "SQL", "Git", "REST API", "TypeScript",
        ],
        "bonus": [
            "Docker", "AWS", "Redis", "Testing", "CI/CD", "MongoDB", "System Design",
        ],
        "description": "Builds end-to-end web applications across UI, API, and database layers.",
    },
    "Frontend Developer": {
        "core": [
            "HTML", "CSS", "JavaScript", "TypeScript", "React",
            "Responsive Design", "Git", "REST API", "Accessibility",
        ],
        "bonus": [
            "Next.js", "Tailwind CSS", "Testing", "Performance", "State Management", "Figma",
        ],
        "description": "Crafts fast, accessible, and responsive user interfaces for the web.",
    },
    "Backend Developer": {
        "core": [
            "Python", "Java", "SQL", "REST API", "Git",
            "Authentication", "Databases", "Data Structures", "Linux",
        ],
        "bonus": [
            "Docker", "Redis", "Microservices", "AWS", "CI/CD", "System Design", "Testing",
        ],
        "description": "Designs reliable APIs, services, authentication, and scalable data systems.",
    },
    "Data Analyst": {
        "core": [
            "SQL", "Excel", "Python", "Data Visualization", "Statistics",
            "Power BI", "Tableau", "Data Cleaning", "Communication",
        ],
        "bonus": [
            "Pandas", "NumPy", "A/B Testing", "Looker", "ETL", "Storytelling",
        ],
        "description": "Turns raw business data into actionable insights, dashboards, and decisions.",
    },
    "Data Scientist": {
        "core": [
            "Python", "SQL", "Statistics", "Machine Learning", "Pandas",
            "NumPy", "Data Visualization", "Scikit-learn", "Feature Engineering",
        ],
        "bonus": [
            "Deep Learning", "TensorFlow", "PyTorch", "NLP", "A/B Testing", "Docker", "AWS",
        ],
        "description": "Builds predictive models and statistical solutions from complex datasets.",
    },
    "Cloud & DevOps Engineer": {
        "core": [
            "Linux", "Git", "Docker", "Kubernetes", "AWS",
            "CI/CD", "Terraform", "Networking", "Python", "Monitoring",
        ],
        "bonus": [
            "Azure", "GCP", "Ansible", "Security", "Bash", "Prometheus", "Helm",
        ],
        "description": "Automates infrastructure, deployments, observability, and cloud reliability.",
    },
    "UI/UX Designer": {
        "core": [
            "Figma", "Wireframing", "Prototyping", "User Research",
            "Usability Testing", "Design Systems", "Typography", "Accessibility",
        ],
        "bonus": [
            "HTML", "CSS", "Interaction Design", "Information Architecture", "Analytics",
        ],
        "description": "Designs intuitive, accessible user experiences backed by research and systems.",
    },
    "Cybersecurity Analyst": {
        "core": [
            "Networking", "Linux", "Security", "SIEM", "Threat Analysis",
            "Python", "OWASP", "Firewalls", "Incident Response",
        ],
        "bonus": [
            "Penetration Testing", "Cloud Security", "Cryptography", "Wireshark", "AWS",
        ],
        "description": "Monitors, detects, and defends systems against modern security threats.",
    },
}

# Synonyms so real-world resumes match skills accurately
SKILL_SYNONYMS: dict[str, list[str]] = {
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3", "sass", "scss"],
    "JavaScript": ["javascript", "js", "es6", "ecmascript"],
    "TypeScript": ["typescript", "ts"],
    "React": ["react", "reactjs", "react.js"],
    "Next.js": ["next.js", "nextjs"],
    "Node.js": ["node.js", "nodejs", "express", "express.js"],
    "Python": ["python", "flask", "django", "fastapi"],
    "Java": ["java", "spring", "spring boot"],
    "SQL": ["sql", "mysql", "postgresql", "postgres", "sqlite", "oracle sql"],
    "MongoDB": ["mongodb", "mongo", "nosql"],
    "Git": ["git", "github", "gitlab", "version control"],
    "REST API": ["rest api", "restful", "rest apis", "api development", "apis"],
    "Docker": ["docker", "container", "containers", "containerization"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "Azure": ["azure", "microsoft azure"],
    "GCP": ["gcp", "google cloud"],
    "Redis": ["redis", "caching"],
    "CI/CD": ["ci/cd", "cicd", "github actions", "jenkins", "gitlab ci"],
    "Testing": ["unit testing", "pytest", "jest", "testing", "tdd", "qa"],
    "System Design": ["system design", "scalability", "distributed systems"],
    "Responsive Design": ["responsive design", "responsive", "mobile-first", "flexbox", "grid"],
    "Accessibility": ["accessibility", "a11y", "wcag", "aria"],
    "Tailwind CSS": ["tailwind", "tailwindcss"],
    "Performance": ["web performance", "lighthouse", "optimization"],
    "State Management": ["redux", "zustand", "context api", "state management"],
    "Figma": ["figma", "sketch", "adobe xd"],
    "Authentication": ["authentication", "oauth", "jwt", "auth", "sso"],
    "Databases": ["database", "databases", "dbms", "rdbms"],
    "Data Structures": ["data structures", "algorithms", "dsa"],
    "Linux": ["linux", "ubuntu", "shell", "unix"],
    "Microservices": ["microservices", "microservice"],
    "Excel": ["excel", "spreadsheets", "vlookup", "pivot table"],
    "Data Visualization": ["data visualization", "charts", "matplotlib", "seaborn", "plotly"],
    "Statistics": ["statistics", "statistical", "probability", "hypothesis testing"],
    "Power BI": ["power bi", "powerbi", "dax"],
    "Tableau": ["tableau"],
    "Data Cleaning": ["data cleaning", "data wrangling", "preprocessing"],
    "Communication": ["communication", "presentation", "stakeholder"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "A/B Testing": ["a/b testing", "ab testing", "experimentation"],
    "Looker": ["looker"],
    "ETL": ["etl", "data pipeline", "airflow"],
    "Storytelling": ["storytelling", "data storytelling"],
    "Machine Learning": ["machine learning", "ml", "supervised learning", "regression", "classification"],
    "Scikit-learn": ["scikit-learn", "sklearn"],
    "Feature Engineering": ["feature engineering"],
    "Deep Learning": ["deep learning", "neural networks", "cnn", "rnn"],
    "TensorFlow": ["tensorflow", "keras"],
    "PyTorch": ["pytorch"],
    "NLP": ["nlp", "natural language processing", "transformers", "llm"],
    "Terraform": ["terraform", "iac", "infrastructure as code"],
    "Networking": ["networking", "tcp/ip", "dns", "http", "vpc"],
    "Monitoring": ["monitoring", "observability", "grafana", "datadog"],
    "Ansible": ["ansible"],
    "Security": ["security", "cybersecurity", "infosec", "appsec"],
    "Bash": ["bash", "shell scripting"],
    "Prometheus": ["prometheus"],
    "Helm": ["helm"],
    "Wireframing": ["wireframing", "wireframes", "low-fidelity"],
    "Prototyping": ["prototyping", "prototype"],
    "User Research": ["user research", "interviews", "personas"],
    "Usability Testing": ["usability testing", "user testing"],
    "Design Systems": ["design systems", "design system", "component library"],
    "Typography": ["typography"],
    "Interaction Design": ["interaction design", "micro-interactions"],
    "Information Architecture": ["information architecture", "sitemap"],
    "Analytics": ["analytics", "google analytics", "mixpanel"],
    "SIEM": ["siem", "splunk", "qradar"],
    "Threat Analysis": ["threat analysis", "threat hunting", "mitre"],
    "OWASP": ["owasp", "owasp top 10", "sql injection", "xss"],
    "Firewalls": ["firewall", "firewalls", "ids", "ips"],
    "Incident Response": ["incident response", "soc"],
    "Penetration Testing": ["penetration testing", "pentesting", "kali", "burp suite"],
    "Cloud Security": ["cloud security", "iam"],
    "Cryptography": ["cryptography", "encryption", "tls", "ssl"],
    "Wireshark": ["wireshark", "packet analysis"],
}

# Trusted channels per language to make YouTube links directly useful
LANGUAGE_CHANNELS: dict[str, dict[str, str]] = {
    "en": {"label": "freeCodeCamp / Traversy / CS50", "query_suffix": "full course tutorial English"},
    "te": {"label": "Telugu Web Guru / Pavan / Codegnan Telugu", "query_suffix": "full course tutorial in Telugu"},
    "hi": {"label": "Apna College / CodeWithHarry / Chai aur Code", "query_suffix": "full course tutorial in Hindi"},
    "ta": {"label": "Error Makes Clever / Code io / CyberDude", "query_suffix": "full course tutorial in Tamil"},
    "ml": {"label": "Brototype Malayalam / Crossroads / Code Malayalam", "query_suffix": "full course tutorial in Malayalam"},
    "kn": {"label": "MicroDegree / Simplilearn Kannada / Kannada Tech", "query_suffix": "full course tutorial in Kannada"},
}


def get_youtube_links(skill: str, lang_code: str = "en") -> list[dict[str, str]]:
    """Return direct YouTube search links tailored to the chosen language."""
    lang = lang_code if lang_code in LANGUAGES else "en"
    lang_info = LANGUAGES[lang]
    channel_meta = LANGUAGE_CHANNELS[lang]

    q_course = quote_plus(f"{skill} {channel_meta['query_suffix']}")
    q_project = quote_plus(f"{skill} beginner project tutorial in {lang_info['name']}")

    return [
        {
            "title": f"{skill} — Complete Tutorial ({lang_info['name']})",
            "channel": channel_meta["label"],
            "type": "Full Course",
            "url": f"https://www.youtube.com/results?search_query={q_course}",
        },
        {
            "title": f"{skill} — Hands-on Project ({lang_info['name']})",
            "channel": f"YouTube · {lang_info['native']}",
            "type": "Project Practice",
            "url": f"https://www.youtube.com/results?search_query={q_project}",
        },
    ]
