import os
import re

# Directory paths
TEMPLATES_DIR = 'templates'
OUTPUT_DIR = '.'

# Ensure output directory exists
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 1. Read base.html template
with open(os.path.join(TEMPLATES_DIR, 'base.html'), 'r', encoding='utf-8') as f:
    base_content = f.read()

# Replace url_for in base.html
base_content = base_content.replace("{{ url_for('static', filename='css/style.css') }}", "static/css/style.css")
base_content = base_content.replace("{{ url_for('static', filename='js/main.js') }}", "static/js/main.js")

# Map standard Flask routes to static files
route_map = {
    'href="/"': 'href="index.html"',
    'href="/workouts"': 'href="workouts.html"',
    'href="/plans"': 'href="plans.html"',
    'href="/bmi"': 'href="bmi.html"',
    'href="/nutrition"': 'href="nutrition.html"',
    'href="/progress"': 'href="progress.html"',
    'href="/about"': 'href="about.html"',
    'href="/contact"': 'href="contact.html"',
    'location.href=\'/workouts\'': 'location.href=\'workouts.html\'',
    'location.href=\'/progress\'': 'location.href=\'progress.html\'',
    'location.href=\'/nutrition\'': 'location.href=\'nutrition.html\'',
    'location.href=\'/bmi\'': 'location.href=\'bmi.html\'',
}

for route, file_link in route_map.items():
    base_content = base_content.replace(route, file_link)

# 2. Compile each page template
templates = [f for f in os.listdir(TEMPLATES_DIR) if f.endswith('.html') and f != 'base.html']

for template_name in templates:
    with open(os.path.join(TEMPLATES_DIR, template_name), 'r', encoding='utf-8') as f:
        page_content = f.read()

    # Extract block title
    title_match = re.search(r'{%\s*block\s+title\s*%}(.*?){%\s*endblock\s*%}', page_content, re.DOTALL)
    title = title_match.group(1).strip() if title_match else 'Home'

    # Extract block content
    content_match = re.search(r'{%\s*block\s+content\s*%}(.*?){%\s*endblock\s*%}', page_content, re.DOTALL)
    content = content_match.group(1) if content_match else ''

    # Insert page details into base template
    compiled = base_content.replace('{% block title %}Home{% endblock %}', title)
    compiled = compiled.replace('{% block content %}{% endblock %}', content)

    # Clean remaining template syntax or link updates inside the page content
    for route, file_link in route_map.items():
        compiled = compiled.replace(route, file_link)

    # Save compiled static HTML page
    output_path = os.path.join(OUTPUT_DIR, template_name)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(compiled)
    print(f"Compiled: {template_name} -> {output_path}")

print("Template compilation finished successfully!")
