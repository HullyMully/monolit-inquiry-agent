import argparse
import asyncio

from .agent import InquiryAgent
from .models import InquiryRequest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Обработать текстовое обращение")
    parser.add_argument("--text", required=True, help="Текст обращения")
    parser.add_argument("--request-id", help="Внешний идентификатор запроса")
    return parser


async def run(text: str, request_id: str | None) -> None:
    payload = {"text": text}
    if request_id:
        payload["request_id"] = request_id
    result = await InquiryAgent().process(InquiryRequest.model_validate(payload))
    print(result.model_dump_json(indent=2))


def main() -> None:
    args = build_parser().parse_args()
    asyncio.run(run(args.text, args.request_id))


if __name__ == "__main__":
    main()
