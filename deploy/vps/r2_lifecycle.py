#!/usr/bin/env python3
"""Set the R2 bucket's lifecycle rules (CONTRACTS "Storage and cost rules"): R2 is a short buffer,
Drive is the permanent home.

  bundles/   deleted after 3 days   (render bundles; a late re-edit rebuilds them)
  sources/   deleted after 7 days   (raw files + transcripts; the orchestrator restores them from Drive)
  pieces/    deleted after 30 days  (finals are on Drive by then; the app streams from R2 meanwhile)
  storyblocks/ and anything else: kept
  unfinished multipart uploads: aborted after 1 day

Run once on the server (uses the R2_* names from deploy/.env), and again only if the days change:

  docker compose run --rm -v ./r2_lifecycle.py:/tmp/r2_lifecycle.py orchestrator python3 /tmp/r2_lifecycle.py
  ... python3 /tmp/r2_lifecycle.py --show      # what the bucket has now
  ... python3 /tmp/r2_lifecycle.py --dry-run   # print the rules only
"""
from __future__ import annotations

import argparse
import json
import os
import sys

RULES = [("bundles/", 3), ("sources/", 7), ("pieces/", 30)]


def rules() -> list[dict]:
    out = [{"ID": f"expire-{prefix.rstrip('/')}-{days}d", "Status": "Enabled",
            "Filter": {"Prefix": prefix}, "Expiration": {"Days": days}} for prefix, days in RULES]
    out.append({"ID": "abort-incomplete-uploads-1d", "Status": "Enabled", "Filter": {"Prefix": ""},
                "AbortIncompleteMultipartUpload": {"DaysAfterInitiation": 1}})
    return out


def client():
    import boto3

    return boto3.client(
        "s3", region_name="auto",
        endpoint_url=os.environ.get("R2_ENDPOINT_URL") or f"https://{os.environ['R2_ACCOUNT_ID']}.r2.cloudflarestorage.com",
        aws_access_key_id=os.environ["R2_ACCESS_KEY_ID"], aws_secret_access_key=os.environ["R2_SECRET_ACCESS_KEY"])


def apply(s3, bucket: str) -> None:
    s3.put_bucket_lifecycle_configuration(Bucket=bucket, LifecycleConfiguration={"Rules": rules()})


def show(s3, bucket: str) -> list[dict]:
    try:
        return s3.get_bucket_lifecycle_configuration(Bucket=bucket).get("Rules", [])
    except Exception as e:  # noqa: BLE001 - no configuration yet
        if "NoSuchLifecycleConfiguration" in str(e):
            return []
        raise


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.dry_run:
        print(json.dumps({"Rules": rules()}, indent=1))
        return
    bucket = os.environ.get("R2_BUCKET", "dan-content")
    s3 = client()
    if not a.show:
        apply(s3, bucket)
        print(f"lifecycle rules set on {bucket}")
    for r in show(s3, bucket):
        what = r.get("Expiration", {}).get("Days") or r.get("AbortIncompleteMultipartUpload", {})
        print(f"  {r['ID']}: prefix '{(r.get('Filter') or {}).get('Prefix', '')}' -> {what}")


if __name__ == "__main__":
    sys.exit(main())
