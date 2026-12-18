# Google Business Profile content queue: Ali Onuche John

180 posts (2 per day for 90 days) for the Google Business Profile **Ali Onuche John - Data Expert and AI Consultant**.

- `posts.json`: the queue in posting order (`seq` 1–180), with post text, button, link and image design.
- `render.py`: draws each post's 1200×900 branded image (`npm install && python3 render.py posts.json out p001 p002`).
- `photo.jpg`: portrait used on posters and article cards.
- `progress.txt`: number of posts already published. The daily scheduled task posts the next two and updates this number.

To pause posting, set `progress.txt` to `999`. To skip ahead or repeat, edit the number.
