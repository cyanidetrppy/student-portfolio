# Matthew Angelo M. Castro | Student Portfolio

**Live website:** [View my portfolio](YOUR_GITHUB_PAGES_URL)

A multi-page personal portfolio with a black, red and white theme, built with Python (Flask), HTML and CSS. It includes a password-protected admin page for editing the About, Skills and Projects content without touching the code.

## About Me
I am a 3rd year BSIT student interested in networking and system administration. My goal is to comprehend networking and system administration conveniently. This portfolio presents my skills and my VMware-based projects using Windows Server, DNS and Active Directory.

## Pages
| Page | Description |
|---|---|
| Home | Name, role, short introduction and profile photo on the right |
| About | Program, technical interests and goal, shown as cards |
| Skills | Python, HTML/CSS, JavaScript and VMware, each rated Moderate, with notes showing where each skill is applied |
| Projects | "Project showcase using VMware": five screenshots with purpose, tools and my contribution |
| Contact | "Contact me!" with my email on the left and my photo in the bottom-right background |
| Admin | Login-protected pages to edit About, Skills and Projects and to change the password |

## Elements and Technologies Used

### Front end
- **HTML5**: semantic structure (`header`, `nav`, `main`, `section`, `article`, `figure`, `figcaption`, `footer`)
- **CSS3**: custom properties (colour variables), Flexbox, CSS Grid, gradients, sticky navigation bar, hover and focus states
- **JavaScript**: adds and removes rows in the admin forms
- **Responsive design**: layouts adapt to phones, tablets and desktops using media queries
- **Accessibility**: high-contrast white text on black, alt text on every image, a visible active-page highlight and keyboard focus outlines

### Back end
- **Python 3 and Flask**: routing, sessions, flash messages and file uploads
- **Jinja2 templates**: a shared `base.html` layout and pages that fill in from the data
- **JSON (`content.json`)**: stores all editable content
- **Pillow**: checks, resizes and saves uploaded images
- **Werkzeug**: password hashing

### Admin page and security
- Password login with hashed password storage
- CSRF token on every form
- Login attempt limit (5 tries, then a 5-minute wait)
- Image uploads limited to JPG, PNG, WEBP and GIF, verified as real images
- Text escaped automatically, so typed HTML cannot break the pages

### Lab and tools
- **VMware**: Windows Server lab for the projects
- **Windows Server tools**: DNS Manager, Active Directory Users and Computers, Command Prompt (`ping`, `nslookup`)
- **VS Code**: code editor
- **Git and GitHub**: version control and hosting

## Featured Projects
| Project | Purpose | Tools | My contribution |
|---|---|---|---|
| DNS Zone Configuration | Name resolution for Corp.castrofeuc.com | VMware, Windows Server, DNS Manager | Created the forward lookup zone and A / CNAME records |
| Connectivity Testing with Ping | Verify the router is reachable by name | VMware, Command Prompt | Ran and interpreted ping tests |
| DNS Verification with nslookup | Confirm the router IP resolves to a name | VMware, nslookup | Queried and validated the result |
| Active Directory Security Groups | Organize users by field and role | VMware, Active Directory | Created OUs and the HR-Staff and IT-Admin groups |
| User Group Membership | Role-based access | VMware, Active Directory | Added my account to the IT-Admin group |

## Screenshot
![Preview of my portfolio homepage](static/assets/portfolio-preview.png)

## Run Locally
1. Install Python 3 and open the project folder in VS Code.
2. Install the requirements: `pip install -r requirements.txt`
3. Start the app: `python app.py`
4. Public site: http://127.0.0.1:5000/
5. Admin page: http://127.0.0.1:5000/admin. The first password is `admin123`, so change it under **Password** after logging in.

## Folder Structure
```
site/
├── app.py              Flask app, routes and admin logic
├── content.json        Editable content (About, Skills, Projects)
├── requirements.txt    Python packages (Flask, Pillow)
├── templates/          HTML pages (base, index, about, skills, projects, contact)
│   └── admin/          Admin pages (login, dashboard, about, skills, projects, password)
└── static/
    ├── style.css       Black, red and white theme
    └── assets/         Profile photo and VMware screenshots
```
`admin.json` and `secret.key` are created on the first run. Do not upload them to GitHub.

## Credits
- Portfolio design, content and VMware lab screenshots: Matthew Angelo M. Castro (own work)
- Built with Flask, Jinja2 and Pillow (open-source libraries)

## Contact
- Email: [matt.castro23@yahoo.com]
- GitHub: [https://github.com/cyanidetrppy]
