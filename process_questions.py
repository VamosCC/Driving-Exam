#!/usr/bin/env python3
"""Process raw questions and update the embed JSON for build."""

import json
import re
import os
from collections import OrderedDict, Counter

BASE = os.path.dirname(os.path.abspath(__file__))

# Load raw data
with open(os.path.join(BASE, "raw_questions_all.json"), "r", encoding="utf-8") as f:
    raw = json.load(f)

ky1_raw = raw.get("ky1", [])
ky4_raw = raw.get("ky4", [])

def transform(raw_q):
    answer_str = raw_q.get("answer", "")
    opts = []
    for k in ["option1", "option2", "option3", "option4"]:
        v = raw_q.get(k, "")
        if v:
            v = re.sub(r'^[A-D][、.．]\s*', '', v)
            opts.append(v)
    
    if answer_str in ["对", "错"]:
        qtype = "judge"
        answer = 0 if answer_str == "对" else 1
        opts = ["正确", "错误"]
    elif "," in answer_str:
        qtype = "multi"
        letters = [s.strip()[0] for s in answer_str.split(",")]
        answer = [ord(l) - 65 for l in letters]
    else:
        qtype = "single"
        answer = ord(answer_str[0]) - 65 if answer_str else 0
    
    result = {
        "q": raw_q.get("question", ""),
        "o": opts,
        "a": answer,
        "e": raw_q.get("explain", ""),
        "t": qtype,
        "c": raw_q.get("chapter", "未分类"),
    }
    # Preserve pic field if present
    pic = raw_q.get("pic", "")
    if pic:
        # Extract filename from URL for local reference
        filename = pic.split("/")[-1]
        result["p"] = filename
    return result

# Transform
all_ky1 = [transform(q) for q in ky1_raw]
all_ky4 = [transform(q) for q in ky4_raw]

# Build chapters
def build_chapters(questions):
    ch_map = OrderedDict()
    for q in questions:
        ch = q["c"]
        if ch not in ch_map:
            ch_map[ch] = []
        ch_map[ch].append(q)
    
    chapters = []
    for name, qs in ch_map.items():
        levels = min(8, max(2, len(qs) // 8))
        chapters.append({"name": name, "count": len(qs), "levels": levels})
    return chapters

ch1 = build_chapters(all_ky1)
ch4 = build_chapters(all_ky4)

# Stats
print(f"科目一: {len(all_ky1)} 题, {len(ch1)} 章节")
t1 = Counter(q["t"] for q in all_ky1)
print(f"  题型: {dict(t1)}")
for c in ch1:
    print(f"  {c['name']}: {c['count']}题 -> {c['levels']}关")

print(f"\n科目四: {len(all_ky4)} 题, {len(ch4)} 章节")
t4 = Counter(q["t"] for q in all_ky4)
print(f"  题型: {dict(t4)}")
for c in ch4:
    print(f"  {c['name']}: {c['count']}题 -> {c['levels']}关")

total_levels = sum(c["levels"] for c in ch1) + sum(c["levels"] for c in ch4)
print(f"\n总计: {len(all_ky1)+len(all_ky4)} 题, {total_levels} 关")

# Save embed
output = {"ky1": all_ky1, "ky4": all_ky4, "chapters_ky1": ch1, "chapters_ky4": ch4}
embed_path = os.path.join(BASE, "questions_embed.json")
with open(embed_path, "w", encoding="utf-8") as f:
    json.dump(output, f, ensure_ascii=False, separators=(",", ":"))

size = os.path.getsize(embed_path)
print(f"\nquestions_embed.json: {size/1024:.1f} KB")
