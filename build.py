import os
import shutil
import yaml
import markdown2
from jinja2 import Environment, FileSystemLoader
from PIL import Image
from feedgen.feed import FeedGenerator
from datetime import datetime
import re

# --- Configuration ---
SITE_URL = "https://yourdomain.com/"  # Change this to your domain
POSTS_SOURCE_DIR = "posts"
OUTPUT_DIR = "dist"  # The folder containing the final static site
TEMPLATES_DIR = "templates"
STATIC_DIR = "static"
SITE_TITLE = "My Minimalist Blog"
SITE_DESCRIPTION = "A lightweight blog built with Python and Markdown."

# Initialize Jinja2
env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))
post_template = env.get_template("post.html")
index_template = env.get_template("index.html")

def optimize_image(image_path, output_folder, post_source_dir):
    """Converts image to WebP and returns the new filename."""
    if not os.path.exists(image_path):
        return None
    
    img = Image.open(image_path)
    filename = os.path.basename(image_path)
    name, ext = os.path.splitext(filename)
    webp_filename = f"{name}.webp"
    
    img.save(os.path.join(output_folder, webp_filename), "WEBP", quality=80)
    shutil.copy2(image_path, os.path.join(output_folder, filename))
    
    return webp_filename, filename

def process_markdown(content, post_source_dir, post_output_dir):
    """Processes markdown, handles image conversion and <picture> tag injection."""
    img_pattern = re.compile(r'!\[(.*?)\]\((.*?)\)')
    found_og_image = None
    
    def img_replace(match):
        nonlocal found_og_image
        alt = match.group(1)
        src = match.group(2)
        
        src_path = os.path.join(post_source_dir, src)
        if os.path.exists(src_path):
            webp, original = optimize_image(src_path, post_output_dir, post_source_dir)
            if not found_og_image:
                found_og_image = webp
            
            return f'''
<picture>
    <source srcset="{webp}" type="image/webp">
    <img src="{original}" alt="{alt}" loading="lazy">
</picture>'''
        return match.group(0)

    processed_markdown = img_pattern.sub(img_replace, content)
    final_html = markdown2.markdown(processed_markdown, extras=["fenced-code-blocks", "tables"])
    
    return final_html, found_og_image

# Prepare Output Directory
if os.path.exists(OUTPUT_DIR):
    shutil.rmtree(OUTPUT_DIR)
os.makedirs(OUTPUT_DIR)

# Copy Static Files
if os.path.exists(STATIC_DIR):
    shutil.copytree(STATIC_DIR, os.path.join(OUTPUT_DIR, STATIC_DIR))

posts_metadata = []

# Process Posts
if not os.path.exists(POSTS_SOURCE_DIR):
    os.makedirs(POSTS_SOURCE_DIR)

for slug in os.listdir(POSTS_SOURCE_DIR):
    post_source_dir = os.path.join(POSTS_SOURCE_DIR, slug)
    if not os.path.isdir(post_source_dir):
        continue
    
    md_file = os.path.join(post_source_dir, "post.md")
    if not os.path.exists(md_file):
        continue
        
    with open(md_file, 'r') as f:
        raw_content = f.read()
        
    parts = raw_content.split('---', 2)
    if len(parts) < 3:
        continue
        
    metadata = yaml.safe_load(parts[1])
    md_body = parts[2]
    
    post_output_dir = os.path.join(OUTPUT_DIR, slug)
    os.makedirs(post_output_dir, exist_ok=True)
    
    html_body, og_image = process_markdown(md_body, post_source_dir, post_output_dir)
    
    if 'description' not in metadata:
        metadata['description'] = md_body[:160].strip().replace('\n', ' ') + '...'
        
    post_data = {
        'title': metadata.get('title', slug),
        'date': metadata.get('date', datetime.now()),
        'description': metadata.get('description', ''),
        'slug': slug,
        'content': html_body,
        'og_image': og_image,
        'site_url': SITE_URL
    }
    
    rendered_html = post_template.render(**post_data)
    with open(os.path.join(post_output_dir, "index.html"), 'w') as f:
        f.write(rendered_html)
        
    posts_metadata.append(post_data)

# Sort and Generate Index/RSS
posts_metadata.sort(key=lambda x: x['date'], reverse=True)

index_html = index_template.render(posts=posts_metadata, site_url=SITE_URL)
with open(os.path.join(OUTPUT_DIR, "index.html"), 'w') as f:
    f.write(index_html)

fg = FeedGenerator()
fg.id(SITE_URL)
fg.title(SITE_TITLE)
fg.link(href=SITE_URL, rel='alternate')
fg.description(SITE_DESCRIPTION)

for post in posts_metadata:
    fe = fg.add_entry()
    fe.id(SITE_URL + post['slug'] + "/")
    fe.title(post['title'])
    fe.link(href=SITE_URL + post['slug'] + "/")
    fe.published(post['date'].strftime('%Y-%m-%dT%H:%M:%SZ'))
    fe.description(post['description'])
    fe.content(post['content'], type='html')

fg.rss_file(os.path.join(OUTPUT_DIR, 'feed.xml'))

print(f"Successfully built {len(posts_metadata)} posts in /{OUTPUT_DIR}")
