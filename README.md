# MinimalBlog RSS Engine

A lightweight, zero-JS, static-site generator for minimalist blogs. Built for people who want to own their content and reach readers via RSS.

## Features
- **Markdown-first:** Write your posts in simple Markdown.
- **Image Optimization:** Automatically converts images to WebP with JPEG fallbacks.
- **Full-Text RSS:** Generates a valid `feed.xml` for all your posts.
- **Zero JS:** Blazing fast performance with pure HTML and CSS.
- **Self-Contained:** Everything is rendered into a `dist/` folder ready for any static host.

## Quick Start

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Create a Post:**
   Create a folder in `posts/my-post/` and add a `post.md` file:
   ```markdown
   ---
   title: My First Post
   date: 2025-05-11
   description: A brief summary.
   ---
   Your content here...
   ```

3. **Build your site:**
   ```bash
   python3 build.py
   ```

4. **Deploy:**
   Upload the contents of the `dist/` folder to Cloudflare Pages, GitHub Pages, or any static host.

## Configuration
Update the `SITE_URL` and metadata in `build.py` to match your own domain and title.

## License
MIT
