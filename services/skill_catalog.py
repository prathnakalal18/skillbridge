"""Curated technical skill ontology, aliases, related-skill graph, resources, job roles, and quizzes."""

SKILL_CATEGORIES = [
    ("Programming Languages", "Core general-purpose and scripting languages.", "bi-code-square"),
    ("Frameworks", "Backend, frontend, and full-stack software frameworks.", "bi-layers"),
    ("Web Technologies", "Frontend markup, styling, APIs, and web standards.", "bi-globe"),
    ("Databases", "Relational and NoSQL database systems and querying.", "bi-database"),
    ("Tools and Technologies", "Version control, containers, editors, and dev tooling.", "bi-tools"),
    ("Data & AI/ML", "Analytics, visualization, NLP, and machine learning libraries.", "bi-cpu"),
    ("Cloud & DevOps", "Cloud platforms, CI/CD, Linux, and deployment workflows.", "bi-cloud-check"),
    ("Core CS Concepts", "Data structures, algorithms, OOP, OS, and networking.", "bi-diagram-3"),
]

# Canonical skill -> dict(category, aliases, related, description)
SKILL_DEFINITIONS = {
    # Programming Languages
    "Python": {
        "category": "Programming Languages",
        "aliases": ["python3", "python 3", "py"],
        "related": [],
        "description": "High-level programming language widely used for web, automation, and AI.",
    },
    "Java": {
        "category": "Programming Languages",
        "aliases": ["core java", "java se", "java 8", "java 11", "java 17"],
        "related": ["Kotlin"],
        "description": "Object-oriented language for enterprise backend and Android development.",
    },
    "JavaScript": {
        "category": "Programming Languages",
        "aliases": ["js", "es6", "ecmascript", "vanilla js"],
        "related": ["TypeScript"],
        "description": "Core scripting language for interactive web applications.",
    },
    "TypeScript": {
        "category": "Programming Languages",
        "aliases": ["ts"],
        "related": ["JavaScript"],
        "description": "Statically typed superset of JavaScript.",
    },
    "C": {
        "category": "Programming Languages",
        "aliases": ["c language", "ansi c"],
        "related": ["C++"],
        "description": "Foundational procedural systems programming language.",
    },
    "C++": {
        "category": "Programming Languages",
        "aliases": ["cpp", "c/c++"],
        "related": ["C"],
        "description": "High-performance object-oriented language for systems and DSA.",
    },
    "C#": {
        "category": "Programming Languages",
        "aliases": ["csharp", "c-sharp"],
        "related": [".NET", "Java", "OOP"],
        "description": "Modern language for .NET backend and game development.",
    },
    "R": {
        "category": "Programming Languages",
        "aliases": ["r language", "r programming", "rstudio"],
        "related": ["Statistics", "Data Visualization", "Python"],
        "description": "Statistical computing and graphics programming language.",
    },
    "Go": {
        "category": "Programming Languages",
        "aliases": ["golang"],
        "related": ["REST API", "Docker", "Microservices"],
        "description": "Fast, concurrent language built for scalable cloud services.",
    },
    "PHP": {
        "category": "Programming Languages",
        "aliases": ["php7", "php8"],
        "related": ["Laravel", "MySQL", "HTML", "Web Development"],
        "description": "Server-side scripting language for web development.",
    },
    "Kotlin": {
        "category": "Programming Languages",
        "aliases": [],
        "related": ["Java", "Android"],
        "description": "Modern JVM language popular for Android development.",
    },
    # Web Technologies
    "HTML": {
        "category": "Web Technologies",
        "aliases": ["html5", "semantic html"],
        "related": ["CSS", "Responsive Design"],
        "description": "Markup language structuring web pages.",
    },
    "CSS": {
        "category": "Web Technologies",
        "aliases": ["css3", "flexbox", "css grid", "sass", "scss"],
        "related": ["HTML", "Bootstrap", "Tailwind CSS", "Responsive Design"],
        "description": "Stylesheet language controlling layout and presentation on the web.",
    },
    "Responsive Design": {
        "category": "Web Technologies",
        "aliases": ["responsive web design", "mobile first", "media queries"],
        "related": ["CSS", "Bootstrap", "Tailwind CSS", "HTML"],
        "description": "Designing interfaces that adapt across desktop, tablet, and mobile.",
    },
    "REST API": {
        "category": "Web Technologies",
        "aliases": ["rest apis", "restful api", "restful apis", "restful services", "web api", "api development", "apis"],
        "related": ["GraphQL"],
        "description": "Architectural style for building networked HTTP APIs.",
    },
    "GraphQL": {
        "category": "Web Technologies",
        "aliases": [],
        "related": ["REST API"],
        "description": "Query language for flexible API data fetching.",
    },
    "JSON": {
        "category": "Web Technologies",
        "aliases": [],
        "related": ["REST API", "JavaScript", "Python"],
        "description": "Lightweight text format for structured data exchange.",
    },
    "Web Security": {
        "category": "Web Technologies",
        "aliases": ["owasp", "xss", "csrf", "authentication", "jwt", "oauth"],
        "related": ["REST API", "HTTP", "Flask", "Node.js"],
        "description": "Protecting web apps against common vulnerabilities and unauthorized access.",
    },
    "UI/UX Design": {
        "category": "Web Technologies",
        "aliases": ["ui/ux", "ui design", "ux design", "wireframing", "figma"],
        "related": ["HTML", "CSS", "Responsive Design", "Accessibility"],
        "description": "Designing intuitive, accessible, and user-centered interfaces.",
    },
    # Frameworks
    "Flask": {
        "category": "Frameworks",
        "aliases": ["flask framework", "flask-sqlalchemy", "flask-login"],
        "related": ["Django", "FastAPI"],
        "description": "Lightweight Python micro web framework.",
    },
    "Django": {
        "category": "Frameworks",
        "aliases": ["django rest framework", "drf"],
        "related": ["Flask", "FastAPI"],
        "description": "Batteries-included Python web framework.",
    },
    "FastAPI": {
        "category": "Frameworks",
        "aliases": ["fast api"],
        "related": ["Flask", "Django"],
        "description": "Modern high-performance Python API framework.",
    },
    "Bootstrap": {
        "category": "Frameworks",
        "aliases": ["bootstrap 5", "bootstrap5", "bootstrap 4"],
        "related": ["CSS", "HTML", "Responsive Design", "Tailwind CSS"],
        "description": "Popular responsive CSS and UI component framework.",
    },
    "Tailwind CSS": {
        "category": "Frameworks",
        "aliases": ["tailwind", "tailwindcss"],
        "related": ["CSS", "Bootstrap", "Responsive Design"],
        "description": "Utility-first CSS framework for rapid UI styling.",
    },
    "React": {
        "category": "Frameworks",
        "aliases": ["reactjs", "react.js", "react hooks"],
        "related": ["JavaScript", "TypeScript", "Redux", "Next.js", "HTML", "CSS"],
        "description": "Component-based JavaScript library for building user interfaces.",
    },
    "Angular": {
        "category": "Frameworks",
        "aliases": ["angularjs"],
        "related": ["TypeScript", "JavaScript", "React"],
        "description": "Full-featured TypeScript frontend framework.",
    },
    "Vue.js": {
        "category": "Frameworks",
        "aliases": ["vue", "vuejs"],
        "related": ["JavaScript", "React", "HTML", "CSS"],
        "description": "Progressive JavaScript framework for web interfaces.",
    },
    "Next.js": {
        "category": "Frameworks",
        "aliases": ["nextjs"],
        "related": ["React", "JavaScript", "TypeScript", "Node.js"],
        "description": "Full-stack React framework with SSR and routing.",
    },
    "Node.js": {
        "category": "Frameworks",
        "aliases": ["nodejs", "node js"],
        "related": ["JavaScript", "Express.js", "REST API", "TypeScript"],
        "description": "JavaScript runtime for building server-side applications.",
    },
    "Express.js": {
        "category": "Frameworks",
        "aliases": ["express", "expressjs"],
        "related": ["Node.js", "JavaScript", "REST API"],
        "description": "Minimalist Node.js web application framework.",
    },
    "Spring Boot": {
        "category": "Frameworks",
        "aliases": ["spring", "spring mvc", "springboot"],
        "related": ["Java", "REST API", "Microservices", "SQL"],
        "description": "Java framework for production-ready microservices and APIs.",
    },
    "Laravel": {
        "category": "Frameworks",
        "aliases": [],
        "related": ["PHP", "MySQL", "REST API"],
        "description": "Elegant PHP web application framework.",
    },
    ".NET": {
        "category": "Frameworks",
        "aliases": ["dotnet", "asp.net", "asp.net core"],
        "related": ["C#", "SQL", "REST API"],
        "description": "Microsoft cross-platform framework for web and enterprise apps.",
    },
    # Databases
    "SQL": {
        "category": "Databases",
        "aliases": ["structured query language", "sql queries", "rdbms", "relational database"],
        "related": ["MySQL", "PostgreSQL", "SQLite", "Database Design"],
        "description": "Standard language for querying and managing relational databases.",
    },
    "MySQL": {
        "category": "Databases",
        "aliases": ["mariadb"],
        "related": ["SQL", "PostgreSQL", "SQLite", "Database Design"],
        "description": "Widely used open-source relational database management system.",
    },
    "PostgreSQL": {
        "category": "Databases",
        "aliases": ["postgres", "psql"],
        "related": ["SQL", "MySQL", "SQLite", "Database Design"],
        "description": "Advanced open-source object-relational database.",
    },
    "SQLite": {
        "category": "Databases",
        "aliases": ["sqlite3"],
        "related": ["SQL", "MySQL", "PostgreSQL", "SQLAlchemy"],
        "description": "Lightweight embedded relational database engine.",
    },
    "MongoDB": {
        "category": "Databases",
        "aliases": ["mongo", "nosql", "mongoose"],
        "related": ["Node.js", "Database Design", "JSON"],
        "description": "Document-oriented NoSQL database.",
    },
    "Redis": {
        "category": "Databases",
        "aliases": ["caching"],
        "related": ["Docker", "Backend", "SQL"],
        "description": "In-memory data store used for caching and messaging.",
    },
    "SQLAlchemy": {
        "category": "Databases",
        "aliases": ["orm", "sqlalchemy orm"],
        "related": ["SQL", "Python", "Flask", "SQLite", "PostgreSQL"],
        "description": "Python SQL toolkit and Object Relational Mapper.",
    },
    "Database Design": {
        "category": "Databases",
        "aliases": ["schema design", "normalization", "er diagram", "dbms"],
        "related": ["SQL", "MySQL", "PostgreSQL"],
        "description": "Structuring relational tables, keys, and indexes efficiently.",
    },
    # Tools and Technologies
    "Git": {
        "category": "Tools and Technologies",
        "aliases": ["github", "gitlab", "bitbucket", "version control", "git/github"],
        "related": ["CI/CD", "Linux", "Docker"],
        "description": "Distributed version control system for tracking source code.",
    },
    "Docker": {
        "category": "Tools and Technologies",
        "aliases": ["containers", "containerization", "dockerfile", "docker compose"],
        "related": ["Kubernetes", "Linux", "CI/CD", "AWS"],
        "description": "Platform for packaging and running apps inside containers.",
    },
    "Postman": {
        "category": "Tools and Technologies",
        "aliases": ["api testing", "swagger", "openapi"],
        "related": ["REST API", "Testing"],
        "description": "API platform for testing, debugging, and documenting endpoints.",
    },
    "Unit Testing": {
        "category": "Tools and Technologies",
        "aliases": ["pytest", "unittest", "jest", "junit", "software testing", "testing"],
        "related": [],
        "description": "Automated verification of individual software components.",
    },
    "Jupyter": {
        "category": "Tools and Technologies",
        "aliases": ["jupyter notebook", "google colab", "colab"],
        "related": ["Python", "Pandas", "NumPy", "Machine Learning"],
        "description": "Interactive notebook environment for data science and ML.",
    },
    "Excel": {
        "category": "Tools and Technologies",
        "aliases": ["microsoft excel", "ms excel", "spreadsheets", "pivot tables"],
        "related": ["Data Analysis", "SQL", "Power BI"],
        "description": "Spreadsheet tool for analysis, formulas, and reporting.",
    },
    "Power BI": {
        "category": "Tools and Technologies",
        "aliases": ["powerbi", "bi dashboards"],
        "related": ["Tableau", "Excel", "SQL", "Data Visualization"],
        "description": "Business intelligence tool for interactive dashboards.",
    },
    "Tableau": {
        "category": "Tools and Technologies",
        "aliases": ["tableau desktop"],
        "related": ["Power BI", "Data Visualization", "SQL", "Excel"],
        "description": "Data visualization platform for analytics storytelling.",
    },
    # Data & AI/ML
    "Pandas": {
        "category": "Data & AI/ML",
        "aliases": ["dataframe", "data manipulation"],
        "related": ["Python", "NumPy", "Data Analysis", "SQL"],
        "description": "Python library for structured data manipulation and analysis.",
    },
    "NumPy": {
        "category": "Data & AI/ML",
        "aliases": ["numerical python"],
        "related": ["Python", "Pandas", "Machine Learning"],
        "description": "Foundational Python package for scientific array computing.",
    },
    "Data Analysis": {
        "category": "Data & AI/ML",
        "aliases": ["eda", "exploratory data analysis", "data analytics", "data cleaning"],
        "related": ["Pandas", "SQL", "Excel", "Data Visualization", "Statistics"],
        "description": "Inspecting, cleaning, transforming, and interpreting datasets.",
    },
    "Data Visualization": {
        "category": "Data & AI/ML",
        "aliases": ["matplotlib", "seaborn", "plotly", "chart.js", "charts"],
        "related": ["Pandas", "Power BI", "Tableau", "Data Analysis"],
        "description": "Communicating analytical findings through clear visual charts.",
    },
    "Statistics": {
        "category": "Data & AI/ML",
        "aliases": ["probability", "hypothesis testing", "inferential statistics", "descriptive statistics"],
        "related": ["Data Analysis", "Machine Learning", "R", "Python"],
        "description": "Quantitative methods for inference, uncertainty, and modeling.",
    },
    "Machine Learning": {
        "category": "Data & AI/ML",
        "aliases": ["ml", "supervised learning", "unsupervised learning", "predictive modeling"],
        "related": ["Scikit-learn", "Python", "Statistics", "Deep Learning", "Feature Engineering"],
        "description": "Building algorithms that learn patterns from data.",
    },
    "Scikit-learn": {
        "category": "Data & AI/ML",
        "aliases": ["sklearn", "scikit learn"],
        "related": ["Machine Learning", "Python", "Pandas", "NumPy"],
        "description": "Go-to Python library for classical machine learning models.",
    },
    "Deep Learning": {
        "category": "Data & AI/ML",
        "aliases": ["neural networks", "tensorflow", "pytorch", "keras", "cnn", "rnn"],
        "related": ["Machine Learning", "Python", "NLP", "Computer Vision"],
        "description": "Multi-layer neural network architectures for complex tasks.",
    },
    "NLP": {
        "category": "Data & AI/ML",
        "aliases": ["natural language processing", "spacy", "nltk", "transformers", "text mining"],
        "related": ["Machine Learning", "Python", "Deep Learning", "Scikit-learn"],
        "description": "Computational techniques for understanding and processing human text.",
    },
    "Feature Engineering": {
        "category": "Data & AI/ML",
        "aliases": ["model evaluation", "cross validation", "hyperparameter tuning"],
        "related": ["Machine Learning", "Scikit-learn", "Pandas"],
        "description": "Creating informative input features and validating model quality.",
    },
    "Computer Vision": {
        "category": "Data & AI/ML",
        "aliases": ["opencv", "image processing"],
        "related": ["Deep Learning", "Python", "Machine Learning"],
        "description": "Analyzing and extracting meaning from images and video.",
    },
    # Cloud & DevOps
    "Linux": {
        "category": "Cloud & DevOps",
        "aliases": ["ubuntu", "bash", "shell scripting", "command line", "unix"],
        "related": ["Docker", "Git", "AWS", "CI/CD"],
        "description": "Unix-like OS foundational for servers and cloud infrastructure.",
    },
    "AWS": {
        "category": "Cloud & DevOps",
        "aliases": ["amazon web services", "ec2", "s3", "lambda"],
        "related": ["Cloud Computing", "Docker", "Linux", "Azure", "GCP"],
        "description": "Amazon's cloud platform for compute, storage, and managed services.",
    },
    "Azure": {
        "category": "Cloud & DevOps",
        "aliases": ["microsoft azure"],
        "related": ["Cloud Computing", "AWS", "GCP", "Docker"],
        "description": "Microsoft's cloud computing platform.",
    },
    "GCP": {
        "category": "Cloud & DevOps",
        "aliases": ["google cloud", "google cloud platform"],
        "related": ["Cloud Computing", "AWS", "Azure", "Docker"],
        "description": "Google's cloud infrastructure and AI platform.",
    },
    "Cloud Computing": {
        "category": "Cloud & DevOps",
        "aliases": ["cloud", "cloud deployment", "deployment"],
        "related": ["AWS", "Azure", "GCP", "Docker"],
        "description": "Deploying and scaling services using on-demand cloud resources.",
    },
    "CI/CD": {
        "category": "Cloud & DevOps",
        "aliases": ["github actions", "jenkins", "continuous integration", "continuous deployment", "devops"],
        "related": ["Git", "Docker", "Unit Testing", "Linux"],
        "description": "Automating build, test, and deployment pipelines.",
    },
    "Kubernetes": {
        "category": "Cloud & DevOps",
        "aliases": ["k8s"],
        "related": ["Docker", "Cloud Computing", "CI/CD"],
        "description": "Container orchestration system for scalable deployments.",
    },
    # Core CS Concepts
    "Data Structures": {
        "category": "Core CS Concepts",
        "aliases": ["dsa", "data structures and algorithms", "arrays", "trees", "graphs", "linked list"],
        "related": ["Algorithms", "C++", "Java", "Python"],
        "description": "Organizing data efficiently for fast retrieval and updates.",
    },
    "Algorithms": {
        "category": "Core CS Concepts",
        "aliases": ["problem solving", "dynamic programming", "sorting", "searching", "time complexity"],
        "related": ["Data Structures", "C++", "Java", "Python"],
        "description": "Step-by-step computational procedures and complexity analysis.",
    },
    "OOP": {
        "category": "Core CS Concepts",
        "aliases": ["object oriented programming", "object-oriented programming", "oops", "design patterns"],
        "related": ["Java", "Python", "C++", "Software Engineering"],
        "description": "Modular software design using encapsulation, inheritance, and polymorphism.",
    },
    "Operating Systems": {
        "category": "Core CS Concepts",
        "aliases": ["os", "multithreading", "concurrency", "process management"],
        "related": ["Linux", "C", "Computer Networks"],
        "description": "Core principles of processes, memory, threads, and scheduling.",
    },
    "Computer Networks": {
        "category": "Core CS Concepts",
        "aliases": ["networking", "tcp/ip", "http", "https", "dns"],
        "related": ["REST API", "Web Security", "Operating Systems"],
        "description": "How data travels across networked systems and web protocols.",
    },
    "Agile": {
        "category": "Core CS Concepts",
        "aliases": ["scrum", "jira", "sdlc", "software engineering", "software development lifecycle"],
        "related": ["Git", "Unit Testing", "CI/CD"],
        "description": "Iterative software delivery methodology and team collaboration.",
    },
    "Microservices": {
        "category": "Core CS Concepts",
        "aliases": ["system design", "distributed systems"],
        "related": ["REST API", "Docker", "Spring Boot", "Redis"],
        "description": "Structuring applications as independently deployable services.",
    },
}

# Predefined Career Roles (labeled clearly as Recommended Career Roles — not fake live vacancies)
PREDEFINED_JOB_ROLES = [
    {
        "title": "Python Developer",
        "category": "Backend Engineering",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Build reliable backend services, web applications, and APIs using Python. "
            "Collaborate on database design, REST API development, testing, and version control with Git."
        ),
        "skills": [
            ("Python", "High"),
            ("Flask", "High"),
            ("SQL", "High"),
            ("REST API", "High"),
            ("Git", "Medium"),
            ("HTML", "Medium"),
            ("CSS", "Medium"),
            ("JavaScript", "Medium"),
            ("Unit Testing", "Low"),
            ("Docker", "Low"),
        ],
    },
    {
        "title": "Web Developer",
        "category": "Full-Stack Web",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Design, build, and maintain responsive websites and web applications spanning "
            "frontend UI, backend endpoints, relational databases, and Git workflows."
        ),
        "skills": [
            ("HTML", "High"),
            ("CSS", "High"),
            ("JavaScript", "High"),
            ("Bootstrap", "Medium"),
            ("Responsive Design", "High"),
            ("Git", "Medium"),
            ("SQL", "Medium"),
            ("REST API", "Medium"),
            ("Python", "Low"),
            ("Flask", "Low"),
        ],
    },
    {
        "title": "Frontend Developer",
        "category": "Frontend Engineering",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Craft modern, accessible, responsive web interfaces using semantic HTML, modern CSS, "
            "JavaScript, and component frameworks while integrating smoothly with REST APIs."
        ),
        "skills": [
            ("HTML", "High"),
            ("CSS", "High"),
            ("JavaScript", "High"),
            ("React", "High"),
            ("Responsive Design", "High"),
            ("Bootstrap", "Medium"),
            ("TypeScript", "Medium"),
            ("REST API", "Medium"),
            ("Git", "Medium"),
            ("UI/UX Design", "Low"),
        ],
    },
    {
        "title": "Backend Developer",
        "category": "Backend Engineering",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Architect server-side logic, secure authentication, scalable REST APIs, and relational "
            "or NoSQL database schemas for production web applications."
        ),
        "skills": [
            ("Python", "High"),
            ("SQL", "High"),
            ("REST API", "High"),
            ("Database Design", "High"),
            ("Git", "High"),
            ("Flask", "Medium"),
            ("Node.js", "Medium"),
            ("Web Security", "Medium"),
            ("Docker", "Low"),
            ("Linux", "Low"),
        ],
    },
    {
        "title": "Data Analyst",
        "category": "Data & Analytics",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Collect, clean, analyze, and visualize business datasets to uncover actionable insights "
            "using SQL, Python/Pandas, Excel, statistics, and BI dashboards."
        ),
        "skills": [
            ("SQL", "High"),
            ("Excel", "High"),
            ("Python", "High"),
            ("Pandas", "High"),
            ("Data Analysis", "High"),
            ("Data Visualization", "High"),
            ("Statistics", "Medium"),
            ("Power BI", "Medium"),
            ("Tableau", "Low"),
            ("NumPy", "Low"),
        ],
    },
    {
        "title": "Machine Learning Intern",
        "category": "Artificial Intelligence",
        "experience_level": "Internship / Fresher",
        "description": (
            "Assist with dataset preprocessing, exploratory analysis, feature engineering, "
            "and training/evaluating classical and NLP machine learning models in Python."
        ),
        "skills": [
            ("Python", "High"),
            ("NumPy", "High"),
            ("Pandas", "High"),
            ("Machine Learning", "High"),
            ("Scikit-learn", "High"),
            ("Statistics", "Medium"),
            ("Jupyter", "Medium"),
            ("Feature Engineering", "Medium"),
            ("NLP", "Low"),
            ("Git", "Low"),
        ],
    },
    {
        "title": "Software Developer",
        "category": "Software Engineering",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Develop, test, and debug maintainable software applications grounded in strong "
            "data structures, algorithms, OOP, databases, and collaborative engineering practices."
        ),
        "skills": [
            ("Data Structures", "High"),
            ("Algorithms", "High"),
            ("OOP", "High"),
            ("Python", "Medium"),
            ("Java", "Medium"),
            ("SQL", "High"),
            ("Git", "High"),
            ("Unit Testing", "Medium"),
            ("Operating Systems", "Low"),
            ("Agile", "Low"),
        ],
    },
    {
        "title": "Junior Data Scientist",
        "category": "Data & AI/ML",
        "experience_level": "Entry Level / Fresher",
        "description": (
            "Turn raw data into predictive models and clear business narratives by combining "
            "Python, statistics, SQL, machine learning, feature engineering, and visualization."
        ),
        "skills": [
            ("Python", "High"),
            ("SQL", "High"),
            ("Statistics", "High"),
            ("Pandas", "High"),
            ("NumPy", "High"),
            ("Machine Learning", "High"),
            ("Scikit-learn", "High"),
            ("Data Visualization", "Medium"),
            ("Feature Engineering", "Medium"),
            ("Deep Learning", "Low"),
        ],
    },
]

# Real, curated learning resources (official documentation & reputable free learning sites)
LEARNING_RESOURCES = [
    ("Python", "Official Python Tutorial", "Python.org", "Documentation", "https://docs.python.org/3/tutorial/", "10–15 hours", "Beginner", "Comprehensive official guide covering Python syntax, data structures, and modules."),
    ("Flask", "Flask Quickstart & Official Tutorial", "Pallets / Flask Docs", "Documentation", "https://flask.palletsprojects.com/en/stable/tutorial/", "6–10 hours", "Beginner", "Build a complete blog app step-by-step with Flask routing, templates, and SQLite."),
    ("Django", "Django Official Getting Started Tutorial", "Django Project", "Documentation", "https://docs.djangoproject.com/en/stable/intro/tutorial01/", "10–14 hours", "Beginner", "Learn Django models, views, templates, and admin site fundamentals."),
    ("FastAPI", "FastAPI Official User Guide", "FastAPI Docs", "Documentation", "https://fastapi.tiangolo.com/tutorial/", "6–8 hours", "Intermediate", "Build typed, high-performance Python REST APIs with auto-generated OpenAPI docs."),
    ("SQL", "SQLBolt Interactive SQL Lessons", "SQLBolt", "Practice", "https://sqlbolt.com/", "5–8 hours", "Beginner", "Hands-on browser exercises covering SELECT, JOINs, aggregations, and schema design."),
    ("MySQL", "MySQL Official Getting Started Guide", "MySQL Docs", "Documentation", "https://dev.mysql.com/doc/refman/8.4/en/tutorial.html", "6–8 hours", "Beginner", "Learn querying, indexing, and administration with MySQL."),
    ("PostgreSQL", "PostgreSQL Tutorial", "PostgreSQL.org", "Documentation", "https://www.postgresql.org/docs/current/tutorial.html", "6–10 hours", "Intermediate", "Explore relational concepts, joins, transactions, and PostgreSQL features."),
    ("SQLite", "SQLite Tutorial & SQL Basics", "SQLite.org", "Documentation", "https://www.sqlite.org/docs.html", "3–5 hours", "Beginner", "Lightweight embedded database fundamentals and best practices."),
    ("SQLAlchemy", "SQLAlchemy Unified Tutorial", "SQLAlchemy Docs", "Documentation", "https://docs.sqlalchemy.org/en/20/tutorial/", "6–8 hours", "Intermediate", "Master ORM models, relationships, and efficient querying in Python."),
    ("MongoDB", "MongoDB University Free Courses", "MongoDB", "Course", "https://learn.mongodb.com/", "8–12 hours", "Beginner", "Learn document data modeling, CRUD operations, and aggregation pipelines."),
    ("Database Design", "Database Normalization & ER Modeling", "freeCodeCamp", "Course", "https://www.freecodecamp.org/news/database-normalization-1nf-2nf-3nf-table-examples/", "4–6 hours", "Beginner", "Design clean relational schemas with 1NF, 2NF, 3NF, and foreign keys."),
    ("HTML", "MDN HTML Structuring the Web", "MDN Web Docs", "Documentation", "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Structuring_content", "4–6 hours", "Beginner", "Semantic HTML5 elements, forms, tables, and accessibility basics."),
    ("CSS", "MDN CSS Styling Basics", "MDN Web Docs", "Documentation", "https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Styling_basics", "6–10 hours", "Beginner", "Modern CSS selectors, Flexbox, CSS Grid, and visual styling."),
    ("Responsive Design", "web.dev Learn Responsive Design", "Google web.dev", "Course", "https://web.dev/learn/design", "5–7 hours", "Beginner", "Media queries, fluid typography, and mobile-first layout patterns."),
    ("Bootstrap", "Bootstrap 5 Official Documentation", "Bootstrap", "Documentation", "https://getbootstrap.com/docs/5.3/getting-started/introduction/", "3–5 hours", "Beginner", "Grid system, responsive utilities, cards, modals, and dashboard layouts."),
    ("Tailwind CSS", "Tailwind CSS Core Concepts", "Tailwind Labs", "Documentation", "https://tailwindcss.com/docs/utility-first", "4–6 hours", "Beginner", "Utility-first styling and responsive component design."),
    ("JavaScript", "MDN JavaScript Guide & Tutorials", "MDN Web Docs", "Documentation", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide", "12–18 hours", "Beginner", "Variables, DOM manipulation, events, async/await, and Fetch API."),
    ("TypeScript", "TypeScript Official Handbook", "TypeScript Docs", "Documentation", "https://www.typescriptlang.org/docs/handbook/intro.html", "6–10 hours", "Intermediate", "Add strong static typing, interfaces, and generics to JavaScript."),
    ("React", "React Official Quick Start & Tutorial", "React.dev", "Documentation", "https://react.dev/learn", "10–15 hours", "Intermediate", "Components, props, state, hooks, and building interactive SPAs."),
    ("Node.js", "Node.js Official Learn Guide", "Node.js", "Documentation", "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs", "8–12 hours", "Intermediate", "Event loop, async I/O, modules, and server-side JavaScript."),
    ("Express.js", "Express.js Official Guide", "Express", "Documentation", "https://expressjs.com/en/starter/installing.html", "5–8 hours", "Intermediate", "Routing, middleware, and building RESTful Node.js backends."),
    ("REST API", "MDN HTTP & REST API Architecture", "MDN Web Docs", "Documentation", "https://developer.mozilla.org/en-US/docs/Glossary/REST", "5–7 hours", "Intermediate", "HTTP methods, status codes, stateless endpoints, and JSON contracts."),
    ("Git", "Pro Git Free Book & GitHub Docs", "Git SCM", "Documentation", "https://git-scm.com/book/en/v2", "5–8 hours", "Beginner", "Commits, branching, merging, pull requests, and collaboration workflows."),
    ("Docker", "Docker Official Get Started Guide", "Docker", "Documentation", "https://docs.docker.com/get-started/", "6–10 hours", "Intermediate", "Images, Dockerfiles, containers, volumes, and Docker Compose."),
    ("Linux", "Linux Journey Interactive Guide", "Linux Journey", "Practice", "https://linuxjourney.com/", "8–12 hours", "Beginner", "Essential shell commands, permissions, processes, and file systems."),
    ("CI/CD", "GitHub Actions Quickstart", "GitHub Docs", "Documentation", "https://docs.github.com/en/actions/get-started/quickstart", "4–6 hours", "Intermediate", "Automate testing, linting, and deployment pipelines on push."),
    ("AWS", "AWS Cloud Practitioner Essentials", "AWS Skill Builder", "Course", "https://aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/", "10–12 hours", "Beginner", "Core cloud concepts, EC2, S3, IAM, and deployment basics."),
    ("Azure", "Microsoft Learn Azure Fundamentals", "Microsoft Learn", "Course", "https://learn.microsoft.com/en-us/training/paths/microsoft-azure-fundamentals-describe-cloud-concepts/", "8–10 hours", "Beginner", "Cloud architecture, compute, storage, and Azure services."),
    ("GCP", "Google Cloud Training Fundamentals", "Google Cloud", "Course", "https://cloud.google.com/learn/training", "8–10 hours", "Beginner", "Core Google Cloud Platform compute, data, and AI services."),
    ("Unit Testing", "pytest Official Getting Started", "pytest", "Documentation", "https://docs.pytest.org/en/stable/getting-started.html", "4–6 hours", "Intermediate", "Write automated unit tests, fixtures, and assertions in Python."),
    ("Postman", "Postman API Fundamentals Guide", "Postman Learning", "Documentation", "https://learning.postman.com/docs/introduction/overview/", "3–4 hours", "Beginner", "Test endpoints, manage collections, and automate API assertions."),
    ("Web Security", "OWASP Top 10 Web Security Risks", "OWASP", "Documentation", "https://owasp.org/www-project-top-ten/", "4–6 hours", "Intermediate", "Understand injection, XSS, CSRF, auth flaws, and secure coding."),
    ("Pandas", "Pandas Official 10 Minutes & User Guide", "Pandas", "Documentation", "https://pandas.pydata.org/docs/user_guide/10min.html", "6–10 hours", "Beginner", "DataFrames, filtering, grouping, merging, and missing data handling."),
    ("NumPy", "NumPy Official Absolute Beginners Guide", "NumPy", "Documentation", "https://numpy.org/doc/stable/user/absolute_beginners.html", "4–6 hours", "Beginner", "Vectorized arrays, broadcasting, indexing, and linear algebra basics."),
    ("Data Analysis", "Kaggle Learn: Pandas & Data Cleaning", "Kaggle", "Course", "https://www.kaggle.com/learn", "8–10 hours", "Beginner", "Hands-on exploratory data analysis notebooks with real datasets."),
    ("Data Visualization", "Matplotlib & Seaborn Official Tutorials", "Matplotlib", "Documentation", "https://matplotlib.org/stable/tutorials/index.html", "5–7 hours", "Beginner", "Build informative bar, line, scatter, histogram, and heatmap visuals."),
    ("Statistics", "Khan Academy Statistics & Probability", "Khan Academy", "Course", "https://www.khanacademy.org/math/statistics-probability", "10–15 hours", "Beginner", "Distributions, mean/variance, p-values, confidence intervals, regression."),
    ("Machine Learning", "Google Machine Learning Crash Course", "Google Developers", "Course", "https://developers.google.com/machine-learning/crash-course", "12–16 hours", "Intermediate", "Practical ML concepts including loss, gradient descent, and evaluation."),
    ("Scikit-learn", "Scikit-learn Official Getting Started", "Scikit-learn", "Documentation", "https://scikit-learn.org/stable/getting_started.html", "8–12 hours", "Intermediate", "Pipelines, classification, regression, clustering, and cross-validation."),
    ("Deep Learning", "PyTorch Official Beginner Tutorials", "PyTorch", "Documentation", "https://pytorch.org/tutorials/beginner/basics/intro.html", "12–16 hours", "Intermediate", "Tensors, autograd, neural network layers, and training loops."),
    ("NLP", "NLTK Book & spaCy 101 Course", "spaCy", "Course", "https://course.spacy.io/", "6–10 hours", "Intermediate", "Tokenization, named entities, TF-IDF, and text classification workflows."),
    ("Feature Engineering", "Kaggle Feature Engineering Course", "Kaggle", "Course", "https://www.kaggle.com/learn/feature-engineering", "5–7 hours", "Intermediate", "Encoding, scaling, mutual information, and validation best practices."),
    ("Excel", "Microsoft Excel Formulas & Pivot Tables", "Microsoft Support", "Documentation", "https://support.microsoft.com/en-us/excel", "5–8 hours", "Beginner", "XLOOKUP, IF formulas, PivotTables, and quick dashboard charts."),
    ("Power BI", "Microsoft Learn: Get Started with Power BI", "Microsoft Learn", "Course", "https://learn.microsoft.com/en-us/training/paths/get-started-power-bi/", "6–8 hours", "Beginner", "Connect datasets, model tables, and publish interactive BI dashboards."),
    ("Tableau", "Tableau Public Free Training Videos", "Tableau", "Video", "https://www.tableau.com/learn/training", "6–8 hours", "Beginner", "Build interactive charts, filters, and executive storytelling dashboards."),
    ("Jupyter", "Project Jupyter Official Documentation", "Jupyter", "Documentation", "https://docs.jupyter.org/en/latest/", "2–3 hours", "Beginner", "Interactive notebooks, markdown reporting, and reproducible experiments."),
    ("Java", "Official Java Tutorials (Dev.java)", "Oracle Dev.java", "Documentation", "https://dev.java/learn/", "12–18 hours", "Beginner", "Core Java syntax, OOP, collections framework, and exception handling."),
    ("Spring Boot", "Spring Boot Official Getting Started", "Spring.io", "Documentation", "https://spring.io/guides", "8–12 hours", "Intermediate", "Build REST APIs and microservices using Spring Boot and JPA."),
    ("C++", "LearnCpp Complete Modern C++ Tutorial", "LearnCpp", "Documentation", "https://www.learncpp.com/", "12–18 hours", "Beginner", "Pointers, STL containers, memory management, and OOP in C++."),
    ("Data Structures", "NeetCode / GeeksforGeeks DSA Guide", "GeeksforGeeks", "Practice", "https://www.geeksforgeeks.org/data-structures/", "15–25 hours", "Intermediate", "Arrays, stacks, queues, trees, heaps, hash maps, and graphs."),
    ("Algorithms", "CP-Algorithms & Sorting/DP Fundamentals", "CP-Algorithms", "Documentation", "https://cp-algorithms.com/", "15–25 hours", "Intermediate", "Greedy, divide & conquer, binary search, DFS/BFS, and dynamic programming."),
    ("OOP", "Refactoring Guru: OOP & Design Patterns", "Refactoring Guru", "Documentation", "https://refactoring.guru/design-patterns", "6–8 hours", "Intermediate", "Encapsulation, polymorphism, SOLID principles, and classic patterns."),
    ("Operating Systems", "OSTEP Free Operating Systems Book", "OSTEP", "Documentation", "https://pages.cs.wisc.edu/~remzi/OSTEP/", "10–14 hours", "Intermediate", "Processes, scheduling, virtual memory, locks, and concurrency."),
    ("Agile", "Atlassian Agile Coach Handbook", "Atlassian", "Documentation", "https://www.atlassian.com/agile", "3–4 hours", "Beginner", "Scrum sprints, user stories, retrospectives, and Kanban boards."),
    ("UI/UX Design", "Laws of UX & Accessibility Principles", "Laws of UX", "Documentation", "https://lawsofux.com/", "4–6 hours", "Beginner", "Usability heuristics, visual hierarchy, contrast, and accessible UI."),
]

# Real multiple-choice skill verification quiz bank
SKILL_QUIZZES = {
    "Python": [
        {
            "question": "Which built-in Python data type is immutable and ordered?",
            "options": ["List", "Dictionary", "Tuple", "Set"],
            "answer": 2,
            "explanation": "Tuples preserve order and cannot be modified after creation.",
        },
        {
            "question": "What does a list comprehension `[x*2 for x in range(3)]` return?",
            "options": ["[0, 2, 4]", "[2, 4, 6]", "[1, 2, 3]", "(0, 2, 4)"],
            "answer": 0,
            "explanation": "range(3) produces 0, 1, 2; doubling each gives [0, 2, 4].",
        },
        {
            "question": "Which keyword is used to define a generator function in Python?",
            "options": ["return", "yield", "async", "gen"],
            "answer": 1,
            "explanation": "`yield` pauses function state and produces values lazily one at a time.",
        },
        {
            "question": "What is the time complexity of looking up a key in a Python dict on average?",
            "options": ["O(n)", "O(log n)", "O(1)", "O(n log n)"],
            "answer": 2,
            "explanation": "Python dictionaries are hash tables with average O(1) lookup.",
        },
    ],
    "Flask": [
        {
            "question": "Which decorator maps a URL path to a Python view function in Flask?",
            "options": ["@app.path()", "@app.route()", "@app.url()", "@app.view()"],
            "answer": 1,
            "explanation": "`@app.route('/path')` registers a URL rule in Flask.",
        },
        {
            "question": "Which template engine does Flask use by default?",
            "options": ["Django Templates", "Mako", "Jinja2", "Handlebars"],
            "answer": 2,
            "explanation": "Flask renders HTML templates using Jinja2.",
        },
        {
            "question": "How do you safely build a URL for a Flask view function inside a template or route?",
            "options": ["hardcode() helper", "url_for()", "redirect_path()", "link_to()"],
            "answer": 1,
            "explanation": "`url_for('endpoint_name')` dynamically generates URLs and avoids broken links.",
        },
        {
            "question": "Which Flask object gives access to submitted form data during a POST request?",
            "options": ["session.form", "request.form", "app.form", "response.body"],
            "answer": 1,
            "explanation": "`request.form` holds parsed HTML form fields from POST requests.",
        },
    ],
    "SQL": [
        {
            "question": "Which SQL clause filters grouped rows after aggregation?",
            "options": ["WHERE", "HAVING", "ORDER BY", "GROUP BY"],
            "answer": 1,
            "explanation": "`WHERE` filters rows before grouping; `HAVING` filters groups after aggregation.",
        },
        {
            "question": "Which JOIN returns all rows from the left table and matched rows from the right?",
            "options": ["INNER JOIN", "RIGHT JOIN", "LEFT JOIN", "CROSS JOIN"],
            "answer": 2,
            "explanation": "LEFT JOIN keeps every row from the left table with NULLs where right matches don't exist.",
        },
        {
            "question": "What ensures every row in a relational table is uniquely identifiable?",
            "options": ["Foreign Key", "Index", "Primary Key", "Default Value"],
            "answer": 2,
            "explanation": "A PRIMARY KEY enforces uniqueness and non-null values on each record.",
        },
        {
            "question": "Why should parameterized queries or an ORM be used in SQL?",
            "options": ["To make HTML faster", "To prevent SQL injection", "To remove foreign keys", "To skip indexes"],
            "answer": 1,
            "explanation": "Parameterized queries separate SQL code from untrusted user input.",
        },
    ],
    "REST API": [
        {
            "question": "Which HTTP status code indicates a new resource was successfully created?",
            "options": ["200 OK", "201 Created", "302 Found", "400 Bad Request"],
            "answer": 1,
            "explanation": "201 Created confirms a POST request successfully created a resource.",
        },
        {
            "question": "Which HTTP method is typically used to delete a resource?",
            "options": ["GET", "POST", "PUT", "DELETE"],
            "answer": 3,
            "explanation": "DELETE instructs the server to remove the identified resource.",
        },
        {
            "question": "What does 'stateless' mean in REST architecture?",
            "options": [
                "No database is used",
                "Each request carries all info needed to process it",
                "Only GET requests are allowed",
                "Responses must be XML",
            ],
            "answer": 1,
            "explanation": "Stateless APIs do not rely on server-stored client state between requests.",
        },
        {
            "question": "Which status code means the client must authenticate before accessing a resource?",
            "options": ["401 Unauthorized", "404 Not Found", "500 Internal Server Error", "204 No Content"],
            "answer": 0,
            "explanation": "401 signals missing or invalid authentication credentials.",
        },
    ],
    "Git": [
        {
            "question": "Which command creates and switches to a new Git branch?",
            "options": ["git branch new", "git checkout -b feature", "git commit -b feature", "git push feature"],
            "answer": 1,
            "explanation": "`git checkout -b <name>` (or `git switch -c <name>`) creates and switches branches.",
        },
        {
            "question": "What does `git status` show?",
            "options": [
                "Remote server CPU usage",
                "Staged, unstaged, and untracked file states",
                "All previous tag versions",
                "Branch merge conflicts only",
            ],
            "answer": 1,
            "explanation": "`git status` displays the state of the working directory and staging area.",
        },
        {
            "question": "Which command downloads remote commits and integrates them into the current branch?",
            "options": ["git init", "git clone", "git pull", "git stage"],
            "answer": 2,
            "explanation": "`git pull` performs a fetch followed by a merge/rebase into the current branch.",
        },
        {
            "question": "What is a Pull Request primarily used for?",
            "options": [
                "Deleting the repository",
                "Code review and proposing branch merges",
                "Installing Python packages",
                "Encrypting commits",
            ],
            "answer": 1,
            "explanation": "Pull Requests allow teams to review, discuss, and test changes before merging.",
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
            "options": ["The original mutated array", "A new transformed array", "A single number", "A boolean"],
            "answer": 1,
            "explanation": "`map()` creates a new array populated with the results of calling a function on each element.",
        },
        {
            "question": "Which operator checks both value AND type equality?",
            "options": ["==", "=", "===", "!="],
            "answer": 2,
            "explanation": "Strict equality (`===`) avoids implicit type coercion.",
        },
        {
            "question": "Which API is standard in modern browsers for making async HTTP requests?",
            "options": ["fetch()", "httpGet()", "domLoad()", "socket()"],
            "answer": 0,
            "explanation": "`fetch()` returns a Promise that resolves to the HTTP response.",
        },
    ],
    "HTML": [
        {
            "question": "Which HTML5 element represents the dominant main content of a page?",
            "options": ["<div>", "<main>", "<header>", "<span>"],
            "answer": 1,
            "explanation": "`<main>` improves semantic structure and screen-reader navigation.",
        },
        {
            "question": "Which attribute improves accessibility by describing an image?",
            "options": ["title", "alt", "src", "href"],
            "answer": 1,
            "explanation": "The `alt` attribute provides alternative text when images fail to load or for assistive tech.",
        },
        {
            "question": "Which input type validates basic email formatting natively in browsers?",
            "options": ["text", "mail", "email", "address"],
            "answer": 2,
            "explanation": "`<input type='email'>` enables built-in email validation and mobile keyboards.",
        },
        {
            "question": "Which tag links an external CSS stylesheet?",
            "options": ["<style>", "<script>", "<link>", "<css>"],
            "answer": 2,
            "explanation": "`<link rel='stylesheet' href='...'>` attaches an external CSS file.",
        },
    ],
    "CSS": [
        {
            "question": "Which CSS layout module is designed for two-dimensional rows AND columns?",
            "options": ["Flexbox", "CSS Grid", "Float", "Inline-block"],
            "answer": 1,
            "explanation": "CSS Grid handles both rows and columns simultaneously.",
        },
        {
            "question": "Which property creates space INSIDE an element's border?",
            "options": ["margin", "padding", "gap", "outline"],
            "answer": 1,
            "explanation": "`padding` separates content from the element's border.",
        },
        {
            "question": "Which rule enables responsive styling based on viewport width?",
            "options": ["@import", "@media", "@keyframes", "@viewport"],
            "answer": 1,
            "explanation": "`@media` queries apply CSS conditionally based on screen characteristics.",
        },
        {
            "question": "In Flexbox, which property aligns items along the main axis?",
            "options": ["align-items", "justify-content", "flex-direction", "place-self"],
            "answer": 1,
            "explanation": "`justify-content` controls alignment along the main axis.",
        },
    ],
    "Pandas": [
        {
            "question": "Which Pandas structure represents a 2D labeled table?",
            "options": ["Series", "DataFrame", "Array", "Tuple"],
            "answer": 1,
            "explanation": "A DataFrame stores tabular data with labeled rows and columns.",
        },
        {
            "question": "Which method removes rows containing missing (NaN) values?",
            "options": ["fillna()", "dropna()", "isna()", "clean()"],
            "answer": 1,
            "explanation": "`dropna()` drops rows or columns containing NaN values.",
        },
        {
            "question": "Which function combines DataFrames based on a shared key column?",
            "options": ["pd.merge()", "pd.split()", "pd.sort()", "pd.describe()"],
            "answer": 0,
            "explanation": "`pd.merge()` performs SQL-style joins between DataFrames.",
        },
        {
            "question": "What does `df.describe()` summarize by default?",
            "options": ["Column types only", "Count, mean, std, min, quartiles, max for numeric columns", "First 5 rows", "Null count only"],
            "answer": 1,
            "explanation": "`describe()` gives quick summary statistics for numeric features.",
        },
    ],
    "Machine Learning": [
        {
            "question": "Why do we split data into training and testing sets?",
            "options": [
                "To double the dataset size",
                "To evaluate generalization on unseen data",
                "To remove labels",
                "To speed up plotting",
            ],
            "answer": 1,
            "explanation": "Testing on unseen data measures real generalization and detects overfitting.",
        },
        {
            "question": "When a model performs great on training data but poorly on test data, it is:",
            "options": ["Underfitting", "Overfitting", "Normalized", "Converged"],
            "answer": 1,
            "explanation": "Overfitting means the model memorized training noise instead of learning general patterns.",
        },
        {
            "question": "Which metric is best suited for imbalanced binary classification?",
            "options": ["Accuracy alone", "F1-Score / Precision-Recall", "MSE", "R-squared"],
            "answer": 1,
            "explanation": "F1 balances precision and recall when classes are uneven.",
        },
        {
            "question": "Which algorithm is commonly used for binary classification?",
            "options": ["Logistic Regression", "K-Means", "PCA", "Apriori"],
            "answer": 0,
            "explanation": "Despite its name, Logistic Regression is a supervised classification algorithm.",
        },
    ],
    "Docker": [
        {
            "question": "What file defines the instructions to build a Docker image?",
            "options": ["docker.yaml", "Dockerfile", "compose.json", "Makefile"],
            "answer": 1,
            "explanation": "A `Dockerfile` specifies base image, dependencies, and startup command.",
        },
        {
            "question": "How is a Docker container different from a Docker image?",
            "options": [
                "A container is a running instance of an image",
                "An image runs live; a container is a text file",
                "They are identical",
                "Containers only work on Windows",
            ],
            "answer": 0,
            "explanation": "Images are immutable templates; containers are live runnable instances.",
        },
        {
            "question": "Which command lists currently running containers?",
            "options": ["docker images", "docker ps", "docker run", "docker build"],
            "answer": 1,
            "explanation": "`docker ps` displays active containers.",
        },
        {
            "question": "Which tool orchestrates multi-container apps defined in YAML?",
            "options": ["Docker Build", "Docker Compose", "Docker Hub", "Docker Login"],
            "answer": 1,
            "explanation": "Docker Compose lets you declare and run multiple linked services together.",
        },
    ],
    "Data Structures": [
        {
            "question": "Which data structure operates on FIFO (First-In, First-Out)?",
            "options": ["Stack", "Queue", "Binary Tree", "Graph"],
            "answer": 1,
            "explanation": "Queues dequeue elements in the exact order they were enqueued.",
        },
        {
            "question": "What is the worst-case search time complexity in a balanced Binary Search Tree?",
            "options": ["O(1)", "O(log n)", "O(n)", "O(n^2)"],
            "answer": 1,
            "explanation": "Each comparison halves the remaining search space in a balanced BST.",
        },
        {
            "question": "Which traversal visits a BST's nodes in sorted ascending order?",
            "options": ["Preorder", "Inorder", "Postorder", "Level-order"],
            "answer": 1,
            "explanation": "Inorder traversal visits Left → Root → Right, producing sorted values.",
        },
        {
            "question": "Which data structure is typically used to implement recursion calls?",
            "options": ["Queue", "Hash Map", "Stack", "Heap"],
            "answer": 2,
            "explanation": "The call stack tracks active function frames using LIFO order.",
        },
    ],
}


def get_quiz_for_skill(skill_name: str):
    """Return quiz questions for a skill, or None if no dedicated bank exists."""
    for key, questions in SKILL_QUIZZES.items():
        if key.lower() == skill_name.strip().lower():
            return questions
    # Provide a clearly labeled general software engineering readiness check for other skills
    return [
        {
            "question": f"When learning a new technical skill like {skill_name}, what demonstrates practical readiness best?",
            "options": [
                "Reading only the title of a tutorial",
                "Building and testing a small hands-on mini-project using it",
                "Skipping documentation completely",
                "Memorizing definitions without writing code or queries",
            ],
            "answer": 1,
            "explanation": "Applying a skill in a small tested project validates real working knowledge.",
        },
        {
            "question": f"Before adding {skill_name} to your resume as a verified skill, what should you be able to explain?",
            "options": [
                "Only its logo and release year",
                "Its core purpose, a real problem you solved with it, and common pitfalls",
                "Nothing — interviews rarely ask about listed skills",
                "Only someone else's code repository",
            ],
            "answer": 1,
            "explanation": "Interviewers evaluate hands-on trade-offs and real usage of skills on your resume.",
        },
        {
            "question": f"Which practice helps retain {skill_name} concepts over the long term?",
            "options": [
                "Cramming for 10 minutes once",
                "Consistent practice, debugging errors, and reviewing official documentation",
                "Copying snippets without understanding them",
                "Avoiding version control",
            ],
            "answer": 1,
            "explanation": "Deliberate practice and reading official docs build durable competency.",
        },
    ]


def is_custom_quiz(skill_name: str) -> bool:
    return any(key.lower() == skill_name.strip().lower() for key in SKILL_QUIZZES)
