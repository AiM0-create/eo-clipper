# Tiny GDAL Clipper (FastAPI)
Endpoints:
- `GET /` → `{"ok": true}` (add `?token=YOUR_TOKEN` if CLIPPER_TOKEN is set)
- `POST /clip` JSON body:
  ```json
  {
    "url": "https://example.com/path/to/cog.tif",
    "roi": { "type": "Polygon", "coordinates": [[[73,19],[74,19],[74,20],[73,20],[73,19]]] },
    "filename": "optional.tif"
  }
  ```

## Deploy on Koyeb
- Create a repo with **app.py** and **Dockerfile** in root
- Koyeb → Create Service → pick the repo → Runtime: Dockerfile → Deploy
- Optional env: `CLIPPER_TOKEN` to require `?token=...` on requests
