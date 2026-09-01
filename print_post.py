import asyncio
import json
import re
import websockets

JETSTREAM_URL = "wss://jetstream2.us-east.bsky.network/subscribe?wantedCollections=app.bsky.feed.post"

HASHTAG_PATTERN = re.compile(r"#(\w+)")


def extract_hashtags(text: str) -> list[str]:
    return HASHTAG_PATTERN.findall(text)


async def listen():
    print("Connecting to Bluesky firehose...")
    async with websockets.connect(JETSTREAM_URL) as ws:
        print("Connected! Waiting for English posts...\n")

        count = 0
        hashtags_seen = 0

        async for raw_message in ws:
            event = json.loads(raw_message)

            if event.get("kind") != "commit":
                continue
            commit = event.get("commit", {})
            if commit.get("operation") != "create":
                continue
            if commit.get("collection") != "app.bsky.feed.post":
                continue

            record = commit.get("record", {})
            text = record.get("text", "")
            if not text:
                continue

            # NEW: skip anything not tagged as English
            langs = record.get("langs", [])
            if "en" not in langs:
                continue

            count += 1
            tags = extract_hashtags(text)

            if tags:
                hashtags_seen += 1
                print(f"[{count}] TEXT: {text[:80]}")
                print(f"      TAGS: {tags}\n")

            if count >= 200:
                print(f"\nChecked {count} English posts, found hashtags in {hashtags_seen} of them.")
                break


if __name__ == "__main__":
    asyncio.run(listen())
