#!/usr/bin/env python3
"""Compare Gemini and keyword-rule predictions with manually reviewed reference labels."""
import csv, json, sys
from pathlib import Path

FIELDS = ("topic", "sentiment", "urgent")

def load_json(path):
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    return {str(x["feedback_id"]): x for x in data["classifications"]}

def main():
    script_dir=Path(__file__).resolve().parent
    root=script_dir if (script_dir/"manual_labels_30_template.csv").exists() else script_dir.parent
    labels_path=Path(sys.argv[1]) if len(sys.argv)>1 else root/"data/manual_labels_30_template.csv"
    keyword_path=Path(sys.argv[2]) if len(sys.argv)>2 else root/"keyword_classifications.json"
    ai_path=Path(sys.argv[3]) if len(sys.argv)>3 else root/"ai_classifications.json"
    with labels_path.open(encoding="utf-8-sig",newline="") as f: labels=list(csv.DictReader(f))
    labels=[x for x in labels if all(x.get("manual_"+k,"").strip() for k in FIELDS)]
    if not labels: raise SystemExit("No completed reference labels found. Fill topic, sentiment, and urgent for the rows reviewed.")
    keyword,ai=load_json(keyword_path),load_json(ai_path)
    def norm(field,value):
        value=str(value).strip().lower()
        return ("true" if value in ("yes","y","true","1") else "false") if field=="urgent" else value
    lines=["Manual-label comparison",f"Comments manually labeled: {len(labels)}",""]
    mismatches={"keyword":[],"AI":[]}
    for name,preds in (("keyword",keyword),("AI",ai)):
        lines.append(name+" accuracy:")
        total_correct=0; total=0
        for field in FIELDS:
            evaluated=[row for row in labels if row["feedback_id"] in preds]
            correct=sum(norm(field,row["manual_"+field])==norm(field,preds[row["feedback_id"]].get(field,"")) for row in evaluated)
            total_correct+=correct;total+=len(evaluated)
            lines.append(f"  {field}: {correct}/{len(evaluated)} ({(100*correct/len(evaluated)):.1f}%)" if evaluated else f"  {field}: no matched predictions")
        lines.append(f"  combined field accuracy: {total_correct}/{total} ({100*total_correct/total:.1f}%)" if total else "  combined field accuracy: no matched predictions")
        for row in labels:
            fid=row["feedback_id"]
            if fid not in preds: continue
            wrong=[field for field in FIELDS if norm(field,row["manual_"+field])!=norm(field,preds[fid].get(field,""))]
            if wrong: mismatches[name].append((fid,wrong,preds[fid]))
        lines.append("")
    lines.append("Examples of differences (manual label vs prediction):")
    for name in ("keyword","AI"):
        lines.append(name+":")
        if not mismatches[name]: lines.append("  No mismatches on the manually labeled rows.")
        for fid,wrong,pred in mismatches[name][:5]:
            lines.append("  "+fid+": "+", ".join(f"{field} manual={next(x['manual_'+field] for x in labels if x['feedback_id']==fid)} / predicted={pred.get(field)}" for field in wrong))
    output=root/"manual_label_comparison.txt"
    output.write_text("\n".join(lines)+"\n",encoding="utf-8")
    print(output.read_text(encoding="utf-8"))
if __name__=="__main__": main()
