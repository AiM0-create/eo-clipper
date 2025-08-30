import os, tempfile, json, subprocess
from typing import Any, Dict, Optional
from fastapi import FastAPI, Response, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Optional bearer-style token. Set CLIPPER_TOKEN in your platform env.
TOKEN: Optional[str] = os.environ.get("CLIPPER_TOKEN")

class ClipReq(BaseModel):
    url: str                         # public HTTP(S) URL to a COG/GeoTIFF
    roi: Dict[str, Any]              # GeoJSON geometry (Polygon/MultiPolygon)
    filename: Optional[str] = None   # optional custom filename

def _run(cmd: str, timeout: int = 900) -> None:
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError(p.stderr or p.stdout)

@app.get("/")
def health(token: Optional[str] = None):
    if TOKEN and token != TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return {"ok": True}

@app.post("/clip")
def clip(payload: ClipReq, token: Optional[str] = None):
    if TOKEN and token != TOKEN:
        raise HTTPException(status_code=401, detail="Unauthorized")

    with tempfile.TemporaryDirectory() as td:
        cutline = os.path.join(td, "roi.geojson")
        with open(cutline, "w", encoding="utf-8") as f:
            json.dump({"type":"FeatureCollection","features":[{"type":"Feature","properties":{},"geometry":payload.roi}]}, f)

        out_tif = os.path.join(td, "out.tif")

        # Enable fast HTTP range reads + GDAL cache
        env = os.environ.copy()
        env["GDAL_HTTP_MULTIRANGE"] = "YES"
        env["CPL_VSIL_CURL_ALLOWED_EXTENSIONS"] = ".tif,.tiff,.jp2,.img,.vrt"
        env["VSI_CACHE"] = "TRUE"
        env["VSI_CACHE_SIZE"] = str(256*1024*1024)

        # Produce a COG so downstream reads are fast
        cmd = (
            f'gdalwarp -cutline "{cutline}" -crop_to_cutline '
            f'-r near -dstalpha -of COG '
            f'"{payload.url}" "{out_tif}"'
        )
        _run(cmd)

        fname = payload.filename or "clip.tif"
        with open(out_tif, "rb") as fh:
            data = fh.read()

    headers = {
        "Content-Type": "image/tiff",
        "Content-Disposition": f'attachment; filename="{fname}"',
        "Cache-Control": "no-store",
    }
    return Response(content=data, headers=headers)
