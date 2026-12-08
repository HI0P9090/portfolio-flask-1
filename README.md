# [Duke Lance E. Torres] Portfolio
**Live website:** [View my portfolio](https://portfolio-flask-1-yfn0.onrender.com/)

## About
I am a BSIT 3rd year student interested in coding, designing and soldering.
My portfolio presents my work in web development, Python programming and graphic design, along with my project contributions.

## Technologies Used

- Python and Flask — backend of the portfolio, page routing and the password-protected admin dashboard
- Frozen-Flask — exports the Flask app into a static site
- HTML, CSS and JavaScript — page layout, styling, animations and the certificate viewer
- Git and VS Code — writing the code and version control
- Render — hosting the live Flask version
- GitHub Pages — website hosting for the static version

## Featured Projects

| Project | Purpose | Tools | My contribution | Evidence |
|---|---|---|---|---|
| Pomodoro Timer WebApp | A Pomodoro timer with a task list, working alarms and a snappy UI, inspired by the Marvel anti-hero Taskmaster | HTML/CSS, JavaScript | Designed and built the app | [View](https://relaxed-cendol-9e1382.netlify.app/) |
| Strava-Like Web Dashboard | A companion performance dashboard with responsive UI cards, progress summaries and interactive activity feeds | HTML, CSS, UI Design, Graphic Design | Designed the interface and built the page | [View](https://hi0p9090.github.io/finals-website-final/) |

## Screenshot

![Preview of my portfolio homepage](static/assets/images/portfolio-preview.png)

## Run Locally

1. Clone or download this repository.
2. Install the dependencies with `pip install -r requirements.txt`.
3. Start the site with `python app.py`, then open http://127.0.0.1:5000 in your browser. To use the admin dashboard, set the `ADMIN_PASSWORD` and `ADMIN_SLUG` environment variables first.

## Folder Structure

- `app.py` — main Flask app and public page
- `admin.py` — admin dashboard routes
- `config.py` — settings
- `store.py` — reads and saves the portfolio content
- `freeze.py` — exports the static site into `docs/`
- `data/content.json` — all portfolio text, skills, certificates and projects
- `templates/` — HTML templates
- `static/` — CSS, JavaScript and images
- `docs/` — static version published on GitHub Pages
- `requirements.txt` — Python dependencies

## Credits

- Flask and Frozen-Flask — open-source Python tools
- Google Fonts — typefaces used on the site
- Taskmaster (Marvel) — inspiration for the Pomodoro Timer WebApp
- Portfolio website — built individually by Duke Lance E. Torres

## Contact

- [GitHub profile](https://github.com/HI0P9090)
