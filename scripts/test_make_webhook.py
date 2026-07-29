from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from studyflow_ai.services.email_service import EmailService


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Envia um e-mail de teste pelo webhook do Make.")
    parser.add_argument("--to", required=True, help="E-mail de destino.")
    parser.add_argument("--subject", default="Teste Make - StudyFlow AI", help="Assunto do e-mail.")
    parser.add_argument(
        "--message",
        default="Tudo certo: o StudyFlow AI conseguiu chamar seu webhook do Make.",
        help="Mensagem do e-mail.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    result = EmailService().send_email(args.to, args.subject, args.message, "manual_test")
    print(result.message)
    if result.status_code is not None:
        print(f"Status HTTP: {result.status_code}")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
