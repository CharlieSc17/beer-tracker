#!/usr/bin/env python3
import argparse, hashlib, json, re
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

MSG = re.compile(r"^\[(\d{1,2}/\d{1,2}/\d{4}), (\d{1,2}:\d{2}:\d{2})\] (.*)$")
SENDER = re.compile(r"^([^:]+?):(?: (.*))?$", re.S)

IMG = ("image omitted", "[Image]")
SYSTEM = (
    "this message was deleted",
    "messages and calls are end-to-end encrypted",
    "created this group",
    "created the group",
    " added ",
    " removed ",
    "<group-history message>",
    "<message_history_notice message>",
)

INVISIBLE = dict.fromkeys(map(ord, "\u200e\u200f\u202a\u202b\u202c\u202d\u202e"), None)

def parse(text):
    rows, cur = [], None
    for raw in text.splitlines():
        raw = raw.translate(INVISIBLE)          # strip LRM etc. first
        m = MSG.match(raw)
        if m:
            if cur:
                rows.append(cur)
            ds, ts, rest = m.groups()
            dt = datetime.strptime(f"{ds} {ts}", "%d/%m/%Y %H:%M:%S")
            s = SENDER.match(rest)
            sender, body = (s.group(1), (s.group(2) or "").strip()) if s else (None, rest)
            cur = {"timestamp": dt, "sender": sender, "body": body, "raw": raw}
        elif cur and raw.strip():                # continuation line of a multi-line message
            cur["body"] += "\n" + raw.strip()
            cur["raw"] += "\n" + raw.strip()
    if cur:
        rows.append(cur)
    return rows

def key(m):
    return hashlib.sha256(f"{m['timestamp'].isoformat(timespec='seconds')}|{m['sender']}|{m['body']}".encode()).hexdigest()

def image(s): 
    return any(x in s for x in IMG)

def system(s,sender): 
    return sender is None or any(x in s.lower() for x in SYSTEM)

def number(s):
    nums=re.findall(r"(?<!\d)(\d{1,5})(?!\d)",re.sub(r"<image omitted>|\[Image\]"," ",s)); return int(nums[-1]) if nums else None

def submissions(msgs):
    out=[]
    for i,m in enumerate(msgs):
        if not image(m["body"]) or system(m["body"],m["sender"]): continue
        n=number(m["body"]); source="same_message" if n is not None else None; paired=None; flags=[]
        if n is None:
            for j in range(i+1,min(i+7,len(msgs))):
                q=msgs[j]
                if q["sender"]!=m["sender"]: continue
                delta=q["timestamp"]-m["timestamp"]
                if delta<timedelta(0) or delta>timedelta(minutes=2): continue
                if re.fullmatch(r"\s*\d{1,5}\s*",q["body"]):
                    n=int(q["body"].strip()); source="next_message"; paired=key(q); flags.append("Running total supplied in following message"); break
        if n is None: flags.append("No running-total number associated with photo")
        out.append({"id":None,"message_key":key(m),"timestamp":m["timestamp"].isoformat(),"date":m["timestamp"].date().isoformat(),"time":m["timestamp"].strftime("%H:%M:%S"),"sender":m["sender"],"reported_total":n,"number_source":source,"paired_message_key":paired,"photo_present_in_export":True,"status":"valid" if n is not None else "review","flags":flags,"raw_message":m["raw"]})
    return out

def build(src,dst,names_path):
    msgs=parse(src.read_text(encoding="utf-8",errors="replace"))
    beers=sorted(submissions(msgs),key=lambda x:x["timestamp"])
    [b.__setitem__("id", i) for i,b in enumerate(beers, 1)]
    names=json.loads(names_path.read_text(encoding="utf-8")) if names_path.exists() else {}

    # Check beers found.
    print(f"Found {len(beers)} beers")

    for b in beers:
        b["display_name"]=names.get(b["sender"],b["sender"])

    dates=Counter(b["date"] for b in beers)
    people=Counter(b["display_name"] for b in beers)
    months=Counter(b["date"][:7] for b in beers)
    hours=Counter(int(b["time"][:2]) for b in beers)
    days=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    weekdays=Counter(days[datetime.fromisoformat(b["date"]).weekday()] for b in beers)
    cumulative=[]
    run=0
    for d in sorted(dates): 
        run+=dates[d]
        cumulative.append({"date":d,"daily":dates[d],"cumulative":run})

    weekly=[]
    if beers:
        ds=[datetime.fromisoformat(b["date"]).date() for b in beers]; c=ds[0]-timedelta(days=ds[0].weekday()); end=ds[-1]
        while c<=end:
            weekly.append({"week_start":c.isoformat(),"beers":sum(c<=datetime.fromisoformat(b["date"]).date()<c+timedelta(days=7) for b in beers)}); c+=timedelta(days=7)
    reported=[b["reported_total"] for b in beers if b["reported_total"] is not None]; mx=max(reported) if reported else None; rs=set(reported); missing=[n for n in range(1,mx+1) if n not in rs] if mx else []
    if beers:
        first=datetime.fromisoformat(beers[0]["timestamp"])
        last=datetime.fromisoformat(beers[-1]["timestamp"])
        elapsed=max((last-first).total_seconds()/86400,1)
        daily=len(beers)/elapsed
        rolling=sum(datetime.fromisoformat(b["timestamp"])>=last-timedelta(days=7) for b in beers)/7
        peak=max(dates.items(),key=lambda x:x[1])
        projection=(last+timedelta(days=max(10000-len(beers),0)/daily)).date().isoformat() if daily else None
    else: 
        first=last=None
        daily=rolling=0
        peak=(None,0)
        projection=None

    data={"schema_version":2,"generated_at":datetime.now().astimezone().isoformat(timespec="seconds"),"source_file":src.name,"target":10000,"summary":{"total_submissions":len(beers),"valid_submissions":sum(b["status"]=="valid" for b in beers),"review_count":sum(b["status"]!="valid" for b in beers),"remaining":max(10000-len(beers),0),"progress":len(beers)/10000,"overall_daily_rate":daily,"overall_weekly_rate":daily*7,"rolling_7_day_rate":rolling,"first_submission":first.isoformat() if first else None,"last_submission":last.isoformat() if last else None,"peak_day":{"date":peak[0],"beers":peak[1]},"projected_completion":projection,"latest_reported_total":mx},"audit":{"chat_messages_parsed":len(msgs),"image_submissions_detected_this_export":len(beers),"new_records_added_this_export":len(beers),"reported_total_unique_values":len(rs),"reported_total_duplicate_records":sum(x for x in Counter(reported).values() if x>1),"missing_reported_numbers":missing},"people":[{"name":p,"beers":n,"share":n/len(beers) if beers else 0} for p,n in people.most_common()],"daily":[{"date":d,"beers":dates[d]} for d in sorted(dates)],"cumulative":cumulative,"weekly":weekly,"weekday":[{"day":d,"beers":weekdays[d]} for d in days],"hour":[{"hour":h,"beers":hours[h]} for h in range(24)],"beers":beers}
    dst.parent.mkdir(parents=True,exist_ok=True); dst.write_text(json.dumps(data,indent=2),encoding="utf-8"); return data

def main():
    ap=argparse.ArgumentParser();
    ap.add_argument("export",type=Path);
    ap.add_argument("--output",type=Path,default=Path("data/beer_data.json"));
    ap.add_argument("--names",type=Path,default=Path("config/names.json"));
    a=ap.parse_args();
    
    d=build(a.export,a.output,a.names);
    print(f"Parsed {d['audit']['chat_messages_parsed']} messages; detected {d['audit']['image_submissions_detected_this_export']} submissions; total {d['summary']['total_submissions']}; review {d['summary']['review_count']}")

if __name__=="__main__":
    main()
