#!/usr/bin/env python3
"""Live smoke test for SAHAYA (read-only / no junk data created)."""

from __future__ import annotations

import argparse
import os
import sys
import time
from typing import Any

import httpx


def _build_api_base(base_url: str, direct_backend: bool) -> str:
    clean = base_url.rstrip("/")
    if direct_backend:
        return f"{clean}/api/v1"
    return f"{clean}/api/v1"


def _health_url(base_url: str, direct_backend: bool) -> str:
    clean = base_url.rstrip("/")
    return f"{clean}/health" if direct_backend else f"{clean}/api/health"


def _check_cookie_flags(set_cookie_headers: list[str]) -> dict[str, Any]:
    if not set_cookie_headers:
        return {
            "present": False,
            "note": "No Set-Cookie header returned (app uses Bearer access_token).",
        }
    joined = "; ".join(set_cookie_headers)
    lower = joined.lower()
    return {
        "present": True,
        "secure": "secure" in lower,
        "httponly": "httponly" in lower,
        "samesite": "samesite=" in lower,
        "raw": joined,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run SAHAYA live smoke tests.")
    parser.add_argument(
        "--base-url",
        default="https://sahaya2.netlify.app",
        help="Base URL of the deployed frontend (default: https://sahaya2.netlify.app)",
    )
    parser.add_argument(
        "--direct-backend",
        action="store_true",
        help="Hit backend directly (/health and /api/v1) instead of Netlify /api proxy.",
    )
    parser.add_argument(
        "--cold",
        action="store_true",
        help="Wait 20 minutes idle before sending the first request and report if > 26s.",
    )
    parser.add_argument(
        "--citizen-email",
        default=os.getenv("SMOKE_CITIZEN_EMAIL", ""),
    )
    parser.add_argument(
        "--staff-email",
        default=os.getenv("SMOKE_STAFF_EMAIL", ""),
    )
    parser.add_argument(
        "--admin-email",
        default=os.getenv("SMOKE_ADMIN_EMAIL", ""),
    )
    parser.add_argument(
        "--password",
        default=os.getenv("SMOKE_PASSWORD", ""),
    )
    args = parser.parse_args()

    missing_env = [
        name
        for name, val in [
            ("SMOKE_CITIZEN_EMAIL", args.citizen_email),
            ("SMOKE_STAFF_EMAIL", args.staff_email),
            ("SMOKE_ADMIN_EMAIL", args.admin_email),
            ("SMOKE_PASSWORD", args.password),
        ]
        if not val
    ]
    if missing_env:
        print(f"ERROR: Missing required environment variables: {', '.join(missing_env)}")
        return 2

    if args.cold:
        print("Waiting 20 minutes (1200s) idle for cold-start measurement...")
        time.sleep(1200)

    health_url = _health_url(args.base_url, args.direct_backend)
    api_base = _build_api_base(args.base_url, args.direct_backend)
    failures: list[str] = []

    with httpx.Client(timeout=90.0, follow_redirects=True) as client:
        # 1. Health check & first-request timing
        t0 = time.perf_counter()
        try:
            r_health = client.get(health_url)
            first_dt = time.perf_counter() - t0
            ctype = r_health.headers.get("content-type", "")
            print(
                f"[1] Health ({health_url}): status={r_health.status_code}, "
                f"time={first_dt:.2f}s, content-type={ctype}"
            )
            if args.cold and first_dt > 26.0:
                print(f"    WARNING: Cold start ({first_dt:.2f}s) exceeded Netlify 26s proxy limit!")
            if r_health.status_code != 200 or "application/json" not in ctype:
                failures.append(
                    f"Health check did not return JSON 200 (got {r_health.status_code}, {ctype})"
                )
            else:
                data = r_health.json()
                if data.get("status") != "ok":
                    failures.append(f"Health status != ok: {data}")
        except Exception as exc:
            first_dt = time.perf_counter() - t0
            failures.append(f"Health check failed after {first_dt:.2f}s: {exc}")
            print(f"[1] Health FAILED: {exc}")

        # 2. Invalid public tracking and verification codes
        for label, path in [
            ("Public Track invalid", "/public/track/INVALID-SMOKE-999"),
            ("Public Verify invalid", "/public/verify/INVALID-SMOKE-999"),
        ]:
            t_p = time.perf_counter()
            r_pub = client.get(f"{api_base}{path}")
            dt_p = time.perf_counter() - t_p
            ctype = r_pub.headers.get("content-type", "")
            print(f"[2] {label}: status={r_pub.status_code}, time={dt_p:.2f}s, ctype={ctype}")
            if r_pub.status_code != 404 or "application/json" not in ctype:
                failures.append(
                    f"{label} expected JSON 404, got {r_pub.status_code} ({ctype})"
                )

        # 3. Demo account logins & refresh cookie inspection
        citizen_token: str | None = None
        for role_label, email in [
            ("Citizen", args.citizen_email),
            ("Staff", args.staff_email),
            ("Manager", args.admin_email),
        ]:
            t_l = time.perf_counter()
            r_login = client.post(
                f"{api_base}/auth/login",
                data={"username": email, "password": args.password},
            )
            dt_l = time.perf_counter() - t_l
            ctype = r_login.headers.get("content-type", "")
            cookies = r_login.headers.get_list("set-cookie")
            cookie_info = _check_cookie_flags(cookies)
            print(
                f"[3] Login {role_label}: status={r_login.status_code}, "
                f"time={dt_l:.2f}s, cookie={cookie_info}"
            )
            if r_login.status_code == 200 and "application/json" in ctype:
                tok = r_login.json().get("access_token")
                if role_label == "Citizen":
                    citizen_token = tok
            else:
                failures.append(
                    f"Login failed for {role_label}: {r_login.status_code} {r_login.text[:120]}"
                )

        # 4. Protected endpoint without token (401) and wrong-role call (403)
        r_unauth = client.get(f"{api_base}/auth/me")
        print(f"[4a] Unauthenticated /auth/me: status={r_unauth.status_code}")
        if r_unauth.status_code != 401:
            failures.append(f"Expected 401 on unauthenticated /auth/me, got {r_unauth.status_code}")

        if citizen_token:
            r_forbidden = client.get(
                f"{api_base}/audit/",
                headers={"Authorization": f"Bearer {citizen_token}"},
            )
            print(f"[4b] Citizen calling /audit/ (wrong role): status={r_forbidden.status_code}")
            if r_forbidden.status_code != 403:
                failures.append(f"Expected 403 on citizen /audit/, got {r_forbidden.status_code}")
        else:
            failures.append("Skipped 403 wrong-role check because citizen login failed")

    if failures:
        print("\nSMOKE TEST FAILURES:")
        for f in failures:
            print(f" - {f}")
        return 1

    print("\nALL SMOKE TEST CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
