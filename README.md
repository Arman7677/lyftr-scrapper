Lyftr AI: Universal Website Scraper (MVP)
Developer: Arman
Role: Full Stack Web Developer
This project is a high-performance, section-aware website scraper and JSON viewer. It implements a Static-First with JS-Fallback strategy to ensure high-speed data extraction for static sites while maintaining the capability to render complex, JavaScript-heavy applications using Playwright.

🚀 How to Run the Project
The assignment requires the project to be executable via a shell script. Follow these steps:

Open your terminal in the project root directory.

Make the script executable:

Bash

chmod +x run.sh
Run the script:

Bash

./run.sh
Note: This script will automatically create a virtual environment (venv), install all required dependencies from requirements.txt, and install the necessary Playwright Chromium binaries.

Access the Dashboard: Open your browser and navigate to: http://localhost:8000

🛠️ Environment Details
Language: Python 3.10+

Backend: FastAPI

Scraping Engine:

Static: httpx + BeautifulSoup4

Dynamic: Playwright (Chromium)

Frontend: Modern SPA-style UI built with Tailwind CSS and Lucide Icons

🧪 Primary Test URLs
These three URLs were used to verify the core capabilities of the scraper:

[Static Page] - https://en.wikipedia.org/wiki/Main_Page

Result: Fast extraction of semantic landmarks (Header, Main, Nav) and absolute URL conversion for thousands of links.

[JS-Heavy Page] - https://vercel.com/

Result: Successfully triggered the Playwright fallback to render client-side components and marketing sections.

[Infinite Scroll/Pagination] - https://news.ycombinator.com/

Result: Verified scroll depth logic and interaction recording in the final JSON output.