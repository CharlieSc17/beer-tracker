import sys
sys.path.insert(0, ".")
from scripts.build_data import parse, submissions
def test_pairing():
    rows=parse("[8/22/26, 8:08:02 AM] Billy Polley: <image omitted>\n[8/22/26, 8:08:05 AM] Billy Polley: 1\n")
    b=submissions(rows); assert len(b)==1 and b[0]["reported_total"]==1
if __name__=="__main__": test_pairing(); print("parser test OK")
