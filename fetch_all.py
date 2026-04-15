#!/usr/bin/env python3
"""Bulk fetch driving exam questions from the free API."""

import urllib.request
import json
import time
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE, "raw_questions_all.json")

def fetch_q(t):
    url = f"https://api.52vmy.cn/api/query/jiakao?t={t}&_={int(time.time()*1000)}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
            if data.get("code") == 200 and data.get("data"):
                return data["data"][0]
    except:
        pass
    return None

def fetch_subject(t, target_count, label):
    seen = set()
    questions = []
    attempts = 0
    batch_no_dup = 0
    max_no_dup = 500  # Stop if too many duplicates in a row
    
    print(f"=== 抓取{label} (目标: {target_count}题) ===")
    
    while len(questions) < target_count and attempts < target_count * 5:
        try:
            q = fetch_q(t)
            if q:
                key = q.get("question", "")
                if key and key not in seen:
                    seen.add(key)
                    questions.append(q)
                    batch_no_dup = 0
                    if len(questions) % 200 == 0:
                        print(f"  进度: {len(questions)}/{target_count} ({len(seen)} unique seen)")
                else:
                    batch_no_dup += 1
                    if batch_no_dup >= max_no_dup:
                        print(f"  连续{max_no_dup}次无新题，停止抓取")
                        break
        except:
            pass
        attempts += 1
        time.sleep(0.15)  # Fast but not too aggressive
    
    print(f"  完成: {len(questions)} 题 (尝试{attempts}次)")
    return questions

# Check existing progress
existing = {}
if os.path.exists(RAW_PATH):
    with open(RAW_PATH, "r", encoding="utf-8") as f:
        existing = json.load(f)
    print(f"已有数据: {len(existing.get('ky1', []))} 科一, {len(existing.get('ky4', []))} 科四")

# Fetch 科目一 (target ~2300)
ky1_target = 2309
ky1_existing = existing.get("ky1", [])
if len(ky1_existing) >= ky1_target:
    print(f"科目一已有 {len(ky1_existing)} 题，跳过")
    ky1_new = ky1_existing
else:
    ky1_new = fetch_subject("1", ky1_target, "科目一")
    # Merge with existing
    seen = set(q.get("question", "") for q in ky1_existing)
    for q in ky1_new:
        if q.get("question", "") not in seen:
            ky1_existing.append(q)
            seen.add(q.get("question", ""))
    ky1_new = ky1_existing
    print(f"  科目一合计: {len(ky1_new)} 题")

print()

# Fetch 科目四 (target ~1235)
ky4_target = 1235
ky4_existing = existing.get("ky4", [])
if len(ky4_existing) >= ky4_target:
    print(f"科目四已有 {len(ky4_existing)} 题，跳过")
    ky4_new = ky4_existing
else:
    ky4_new = fetch_subject("4", ky4_target, "科目四")
    seen = set(q.get("question", "") for q in ky4_existing)
    for q in ky4_new:
        if q.get("question", "") not in seen:
            ky4_existing.append(q)
            seen.add(q.get("question", ""))
    ky4_new = ky4_existing
    print(f"  科目四合计: {len(ky4_new)} 题")

# Save
output = {"ky1": ky1_new, "ky4": ky4_new}
with open(RAW_PATH, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, separators=(",", ":"))

size = os.path.getsize(RAW_PATH)
print(f"\n总计: {len(ky1_new)} 科一 + {len(ky4_new)} 科四 = {len(ky1_new)+len(ky4_new)} 题")
print(f"文件大小: {size/1024:.1f} KB")
print(f"已保存到: {RAW_PATH}")
