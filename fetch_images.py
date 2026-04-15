#!/usr/bin/env python3
"""Download all question images and save locally."""

import json
import os
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE, "images")
os.makedirs(IMG_DIR, exist_ok=True)

# Load raw data
with open(os.path.join(BASE, "raw_questions_all.json"), "r", encoding="utf-8") as f:
    data = json.load(f)

# Collect all unique image URLs
urls = {}
for q in data["ky1"] + data["ky4"]:
    if isinstance(q, dict) and q.get("pic"):
        url = q["pic"]
        filename = url.split("/")[-1]
        urls[filename] = url

print(f"Total unique images: {len(urls)}")

def download_image(args):
    filename, url = args
    dest = os.path.join(IMG_DIR, filename)
    if os.path.exists(dest):
        return filename, True, "cached"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read()
        with open(dest, "wb") as f:
            f.write(data)
        return filename, True, f"{len(data)} bytes"
    except Exception as e:
        return filename, False, str(e)

# Download concurrently
success = 0
failed = 0
failed_list = []

items = list(urls.items())
total = len(items)

with ThreadPoolExecutor(max_workers=10) as executor:
    futures = {executor.submit(download_image, item): item for item in items}
    for i, future in enumerate(as_completed(futures)):
        filename, ok, msg = future.result()
        if ok:
            success += 1
        else:
            failed += 1
            failed_list.append((filename, msg))
        if (i + 1) % 50 == 0 or (i + 1) == total:
            print(f"[{i+1}/{total}] OK:{success} FAIL:{failed}")

print(f"\nDone! Success: {success}, Failed: {failed}")
if failed_list:
    print("Failed files:")
    for f, e in failed_list[:20]:
        print(f"  {f}: {e}")

# Check total size
total_size = sum(
    os.path.getsize(os.path.join(IMG_DIR, f))
    for f in os.listdir(IMG_DIR)
    if os.path.isfile(os.path.join(IMG_DIR, f))
)
print(f"\nTotal images dir size: {total_size/1024/1024:.1f} MB")
