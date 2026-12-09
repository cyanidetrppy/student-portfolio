# Student Portfolio with Admin Page — Matthew Angelo M. Castro

A Flask portfolio (black, red and white) with a password-protected admin page for editing the About, Skills and Projects pages.

## Run locally
1. `pip install -r requirements.txt`
2. `python app.py`
3. Public site: http://127.0.0.1:5000/
4. Admin page: http://127.0.0.1:5000/admin — first password is `admin123`. Change it right away under **Password**.

## Files
- `app.py` — Flask app, admin logic, static export
- `content.json` — all editable content (About, Skills, Projects)
- `templates/` — public pages; `templates/admin/` — admin pages
- `static/style.css`, `static/assets/` — styles, profile photo, project screenshots
- `admin.json` and `secret.key` are created on first run. Never upload them to GitHub.

## Publishing
GitHub Pages cannot run Flask. Either:
- Host the Flask app on a Python host such as PythonAnywhere or Render (set the `ADMIN_PASSWORD` and `SECRET_KEY` environment variables), or
- Edit locally, click **Download static site (.zip)** in the admin dashboard, and upload the extracted files to your GitHub Pages repo.

## Contact
matt.castro23@yahoo.com
