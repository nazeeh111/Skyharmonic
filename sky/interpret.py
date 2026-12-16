"""Optional aggregate interpretation, isolated from all numerical workflows.

The default prints the exact request, locally. Even with a configured API key
the program does not transmit without a matching per-request approval digest.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import http.client
import json
import os
from .study.common import read,require,canonical,ROOT


def draft(report):
    """Build a small allowlist from the public study. Never interpolate user text."""
    a=report["pathak"]["alignment"]
    n=a["n"]
    hits=a["association_hits"]
    misses=a["missing_track_answers"]
    require(type(n) is int and n in (12,40),"unexpected study size")
    require(all(type(k) is int and 0<=k<=n for k in (hits,misses)),"invalid aggregate count")
    stats={"reference_comparisons":n,"shape_only_pairing_hits":hits,
           "answers_without_correct_track":misses,"completed_field_trials":0}
    return dict(model="gpt-5-mini",store=False,max_output_tokens=1200,
        instructions="Explain what these archived shape association counts do and do not establish. "
                     "The data are selected passages. Do not estimate locations or infer identities. "
                     "Do not claim field validation. Give two clear sentences for researchers.",
        input=canonical(stats).decode("ascii"))


def approval(body):
    return hashlib.sha256(canonical(body)).hexdigest()


def interpret(report,digest,connection_factory=http.client.HTTPSConnection):
    body=draft(report)
    require(type(digest) is str and hmac.compare_digest(digest,approval(body)),
            "The approved digest does not match this exact summary and prompt.")
    api_key=os.environ.get("OPENAI_API_KEY")
    require(api_key,"Configure OPENAI_API_KEY in the process environment.")
    conn=connection_factory("api.openai.com",timeout=40)
    try:
        conn.request('POST','/v1/responses',body=canonical(body),
            headers={'Authorization':'Bearer '+api_key,'Content-Type':'application/json'})
        resp=conn.getresponse()
        if resp.status!=200:
            raise RuntimeError(f"Responses API returned HTTP {resp.status}; no automatic retry.")
        result=json.loads(resp.read(256_000))
    finally:
        conn.close()
    require(result.get("status")=="completed","Interpretation incomplete.")
    output=[v["text"] for item in result.get("output",[]) if item.get("type")=="message"
            for v in item.get("content",[]) if v.get("type")=="output_text"]
    require(output,"No interpretation text")
    return "\n".join(output)


def main():
    parser=argparse.ArgumentParser(description="Preview the only allowed aggregate interpretation payload.")
    parser.add_argument("--approve",metavar="EXACT_REQUEST_SHA256",
        help="Send the previously reviewed payload to OpenAI. API charges may apply.")
    opt=parser.parse_args()
    report=read(ROOT/"results/study.json")
    if opt.approve is None:
        body=draft(report)
        print(json.dumps(body,indent=2))
        print("Request SHA-256",approval(body))
        print("Preview only. No transmission.")
    else:
        print(interpret(report,opt.approve))


if __name__=="__main__":
    main()
