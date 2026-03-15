from __future__ import annotations

import argparse
import asyncio
import json
import random
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from sqlalchemy import distinct, select
from sqlalchemy.ext.asyncio import create_async_engine

from src.infrastructure.config.settings import Settings
from src.infrastructure.persistence.postgres.models.transaction import TransactionModel

MALE_FIRST_NAMES = [
    "Alexander",
    "Maxim",
    "Artem",
    "Dmitry",
    "Nikita",
    "Ilya",
    "Roman",
    "Kirill",
    "Egor",
    "Andrey",
    "Pavel",
    "Denis",
    "Oleg",
    "Sergey",
    "Ivan",
]

FEMALE_FIRST_NAMES = [
    "Anna",
    "Maria",
    "Elena",
    "Daria",
    "Sofia",
    "Polina",
    "Alina",
    "Ekaterina",
    "Yulia",
    "Irina",
    "Olga",
    "Natalia",
    "Ksenia",
    "Veronika",
    "Valeria",
]

MALE_LAST_NAMES = [
    "Volkov",
    "Morozov",
    "Sokolov",
    "Lebedev",
    "Kozlov",
    "Novikov",
    "Mikhailov",
    "Fedorov",
    "Stepanov",
    "Bogdanov",
]

FEMALE_LAST_NAMES = [
    "Volkova",
    "Morozova",
    "Sokolova",
    "Lebedeva",
    "Kozlova",
    "Novikova",
    "Mikhailova",
    "Fedorova",
    "Stepanova",
    "Bogdanova",
]

CITIES = [
    "Moscow",
    "Saint Petersburg",
    "Kazan",
    "Yekaterinburg",
    "Novosibirsk",
    "Sochi",
    "Nizhny Novgorod",
    "Samara",
    "Rostov-on-Don",
    "Krasnodar",
]

MALE_BIOS = [
    "Product engineer, weekend runner, and a patient coffee explorer.",
    "Builds systems by day, cooks pasta by night, travels whenever possible.",
    "Enjoys mountain trails, live jazz, and conversations without small talk.",
    "Works in tech, values calm mornings, books, and honest people.",
    "Can spend hours choosing a playlist for a road trip and still be late.",
    "Football fan, museum walker, and serial saver of good restaurant pins.",
    "Usually found between a laptop, a gym bag, and a boarding pass.",
    "Likes long city walks, specialty coffee, and learning new things fast.",
    "Design-minded analyst with a weakness for bakeries and old cinemas.",
    "Quiet at first, funny later, reliable always.",
]

FEMALE_BIOS = [
    "Enjoys galleries, long breakfasts, and people who can hold a conversation.",
    "Works in digital, loves cozy trips, and never skips dessert.",
    "Values wit, initiative, and a well-planned spontaneous weekend.",
    "Into yoga, documentaries, and small places with very good food.",
    "Can talk about books, travel routes, and why playlists matter.",
    "Builds products, drinks cappuccino, and keeps a list of dream cities.",
    "Likes smart humor, flowers, and evenings that turn into long walks.",
    "Often choosing between a flight, a concert, and a new recipe.",
    "Warm, attentive, and very serious about finding the best matcha in town.",
    "Prefers depth over noise and real people over perfect profiles.",
]

AVATARS = [
    {
        "id": "male-01",
        "key": "seed-avatars/male-01.jpg",
        "url": "https://images.pexels.com/photos/20355553/pexels-photo-20355553.jpeg?auto=compress&cs=tinysrgb&w=1080&h=1350&fit=crop",
    },
    {
        "id": "male-02",
        "key": "seed-avatars/male-02.jpg",
        "url": "https://images.pexels.com/photos/356147/pexels-photo-356147.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-03",
        "key": "seed-avatars/male-03.jpg",
        "url": "https://images.pexels.com/photos/18442960/pexels-photo-18442960.jpeg?auto=compress&cs=tinysrgb&w=1200&h=1600&fit=crop",
    },
    {
        "id": "male-04",
        "key": "seed-avatars/male-04.jpg",
        "url": "https://images.pexels.com/photos/14868636/pexels-photo-14868636.jpeg?auto=compress&cs=tinysrgb&w=1200&h=900&fit=crop",
    },
    {
        "id": "male-05",
        "key": "seed-avatars/male-05.jpg",
        "url": "https://images.pexels.com/photos/27165559/pexels-photo-27165559.jpeg?auto=compress&cs=tinysrgb&w=1024&h=1365&fit=crop",
    },
    {
        "id": "male-06",
        "key": "seed-avatars/male-06.jpg",
        "url": "https://images.pexels.com/photos/12291879/pexels-photo-12291879.jpeg?auto=compress&cs=tinysrgb&w=1280&h=960&fit=crop",
    },
    {
        "id": "male-07",
        "key": "seed-avatars/male-07.jpg",
        "url": "https://images.pexels.com/photos/17239877/pexels-photo-17239877.jpeg?auto=compress&cs=tinysrgb&w=1000&h=1400&fit=crop",
    },
    {
        "id": "male-08",
        "key": "seed-avatars/male-08.jpg",
        "url": "https://images.pexels.com/photos/4674397/pexels-photo-4674397.jpeg?auto=compress&cs=tinysrgb&w=1400&h=1000&fit=crop",
    },
    {
        "id": "male-09",
        "key": "seed-avatars/male-09.jpg",
        "url": "https://images.pexels.com/photos/15790180/pexels-photo-15790180.jpeg?auto=compress&cs=tinysrgb&w=960&h=1280&fit=crop",
    },
    {
        "id": "male-10",
        "key": "seed-avatars/male-10.jpg",
        "url": "https://images.pexels.com/photos/20380728/pexels-photo-20380728.jpeg?auto=compress&cs=tinysrgb&w=1350&h=1080&fit=crop",
    },
    {
        "id": "female-01",
        "key": "seed-avatars/female-01.jpg",
        "url": "https://images.pexels.com/photos/1660696/pexels-photo-1660696.jpeg?auto=compress&cs=tinysrgb&w=900&h=1400&fit=crop",
    },
    {
        "id": "female-02",
        "key": "seed-avatars/female-02.jpg",
        "url": "https://images.pexels.com/photos/19256898/pexels-photo-19256898.jpeg?auto=compress&cs=tinysrgb&w=1000&h=1350&fit=crop",
    },
    {
        "id": "female-03",
        "key": "seed-avatars/female-03.jpg",
        "url": "https://images.pexels.com/photos/15302315/pexels-photo-15302315.jpeg?auto=compress&cs=tinysrgb&w=1200&h=1600&fit=crop",
    },
    {
        "id": "female-04",
        "key": "seed-avatars/female-04.jpg",
        "url": "https://images.pexels.com/photos/247206/pexels-photo-247206.jpeg?auto=compress&cs=tinysrgb&w=1200&h=900&fit=crop",
    },
    {
        "id": "female-05",
        "key": "seed-avatars/female-05.jpg",
        "url": "https://images.pexels.com/photos/15302311/pexels-photo-15302311.jpeg?auto=compress&cs=tinysrgb&w=1080&h=1350&fit=crop",
    },
    {
        "id": "female-06",
        "key": "seed-avatars/female-06.jpg",
        "url": "https://images.pexels.com/photos/20769916/pexels-photo-20769916.jpeg?auto=compress&cs=tinysrgb&w=1400&h=1000&fit=crop",
    },
    {
        "id": "female-07",
        "key": "seed-avatars/female-07.jpg",
        "url": "https://images.pexels.com/photos/16776041/pexels-photo-16776041.jpeg?auto=compress&cs=tinysrgb&w=1000&h=1400&fit=crop",
    },
    {
        "id": "female-08",
        "key": "seed-avatars/female-08.jpg",
        "url": "https://images.pexels.com/photos/4078809/pexels-photo-4078809.jpeg?auto=compress&cs=tinysrgb&w=1280&h=960&fit=crop",
    },
    {
        "id": "female-09",
        "key": "seed-avatars/female-09.jpg",
        "url": "https://images.pexels.com/photos/26831290/pexels-photo-26831290.jpeg?auto=compress&cs=tinysrgb&w=960&h=1280&fit=crop",
    },
    {
        "id": "female-10",
        "key": "seed-avatars/female-10.jpg",
        "url": "https://images.pexels.com/photos/7881256/pexels-photo-7881256.jpeg?auto=compress&cs=tinysrgb&w=1350&h=1080&fit=crop",
    },
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=150)
    parser.add_argument(
        "--output",
        type=Path,
        default=BASE_DIR / "src" / "infrastructure" / "bootstrap" / "demo_users_data.json",
    )
    return parser.parse_args()


async def collect_in_bank_ids(count: int) -> list[str]:
    settings = Settings() # pyright: ignore[reportCallIssue]
    engine = create_async_engine(settings.database_url.get_secret_value())
    try:
        async with engine.connect() as connection:
            result = await connection.execute(
                select(distinct(TransactionModel.user_bank_id))
                .order_by(TransactionModel.user_bank_id)
                .limit(count)
            )
            unique_ids = [row[0] for row in result]
    finally:
        await engine.dispose()

    if len(unique_ids) < count:
        msg = f"Only found {len(unique_ids)} unique in_bank_id values in DB, expected {count}"
        raise RuntimeError(msg)

    return unique_ids


def build_users(in_bank_ids: list[str]) -> list[dict[str, object]]:
    rng = random.Random(20260314)
    users: list[dict[str, object]] = []
    male_avatar_ids = [avatar["id"] for avatar in AVATARS if avatar["id"].startswith("male-")]
    female_avatar_ids = [avatar["id"] for avatar in AVATARS if avatar["id"].startswith("female-")]

    for index, in_bank_id in enumerate(in_bank_ids, start=1):
        is_male = index % 2 == 1
        first_name = rng.choice(MALE_FIRST_NAMES if is_male else FEMALE_FIRST_NAMES)
        second_name = rng.choice(MALE_LAST_NAMES if is_male else FEMALE_LAST_NAMES)
        city = rng.choice(CITIES)
        description = rng.choice(MALE_BIOS if is_male else FEMALE_BIOS)
        avatar_id = rng.choice(male_avatar_ids if is_male else female_avatar_ids)

        users.append(
            {
                "first_name": first_name,
                "second_name": second_name,
                "gender": "MALE" if is_male else "FEMALE",
                "age": rng.randint(20, 37),
                "city": city,
                "email": f"seed.user.{index:03d}@example.com",
                "description": description,
                "in_bank_id": in_bank_id,
                "avatar_id": avatar_id,
            }
        )

    return users


def main() -> None:
    args = parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)

    in_bank_ids = asyncio.run(collect_in_bank_ids(args.count))
    payload = {
        "avatars": AVATARS,
        "users": build_users(in_bank_ids),
    }

    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(payload, output_file, ensure_ascii=True, indent=2)
        output_file.write("\n")


if __name__ == "__main__":
    main()
