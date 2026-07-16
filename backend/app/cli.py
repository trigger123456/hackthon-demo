import argparse
import asyncio
from pathlib import Path

from app.services.local_runner import run_local_file


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run SceneMind analysis for a local file.")
    parser.add_argument("file", help="Image, video, or audio file path")
    parser.add_argument("--question", default="画面里有什么？现在正在发生什么？")
    args = parser.parse_args()

    result = await run_local_file(Path(args.file), args.question)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    asyncio.run(main())
