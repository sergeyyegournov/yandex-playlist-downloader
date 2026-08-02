#!/usr/bin/env python3
import argparse
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Optional

from yandex_music import Client


@dataclass
class TokenPayload:
    access_token: str
    refresh_token: Optional[str]
    expires_in: Optional[int]
    login: Optional[str]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Get Yandex Music OAuth token via device auth."
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Optional JSON file path to save token payload.",
    )
    parser.add_argument(
        "--no-login-check",
        action="store_true",
        help="Skip client.init()/account check after token retrieval.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    def on_code(code) -> None:
        print(f"Open: {code.verification_url}")
        print(f"Code: {code.user_code}")

    client = Client()
    token = client.device_auth(on_code=on_code)

    login = None
    if not args.no_login_check:
        client.init()
        if client.me and client.me.account:
            login = client.me.account.login

    payload = TokenPayload(
        access_token=token.access_token,
        refresh_token=token.refresh_token,
        expires_in=token.expires_in,
        login=login,
    )

    print(f"access_token:  {payload.access_token}")
    print(f"refresh_token: {payload.refresh_token}")
    print(f"expires_in:    {payload.expires_in}")
    if payload.login:
        print(f"login:         {payload.login}")

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(asdict(payload), ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Saved token payload to: {args.output}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
