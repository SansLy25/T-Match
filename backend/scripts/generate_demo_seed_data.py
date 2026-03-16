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
    "Александр",
    "Максим",
    "Артем",
    "Дмитрий",
    "Никита",
    "Илья",
    "Роман",
    "Кирилл",
    "Егор",
    "Андрей",
    "Павел",
    "Денис",
    "Олег",
    "Сергей",
    "Иван",
    "Михаил",
    "Алексей",
    "Владислав",
    "Тимур",
    "Антон",
    "Матвей",
    "Глеб",
    "Степан",
    "Ярослав",
    "Виктор",
]

FEMALE_FIRST_NAMES = [
    "Анна",
    "Мария",
    "Елена",
    "Дарья",
    "София",
    "Полина",
    "Алина",
    "Екатерина",
    "Юлия",
    "Ирина",
    "Ольга",
    "Наталья",
    "Ксения",
    "Вероника",
    "Валерия",
    "Анастасия",
    "Татьяна",
    "Марина",
    "Ева",
    "Ульяна",
    "Кира",
    "Виктория",
    "Карина",
    "Лилия",
    "Диана",
]

MALE_LAST_NAMES = [
    "Волков",
    "Морозов",
    "Соколов",
    "Лебедев",
    "Козлов",
    "Новиков",
    "Михайлов",
    "Федоров",
    "Степанов",
    "Богданов",
    "Павлов",
    "Орлов",
    "Беляев",
    "Крылов",
    "Громов",
]

FEMALE_LAST_NAMES = [
    "Волкова",
    "Морозова",
    "Соколова",
    "Лебедева",
    "Козлова",
    "Новикова",
    "Михайлова",
    "Федорова",
    "Степанова",
    "Богданова",
    "Павлова",
    "Орлова",
    "Беляева",
    "Крылова",
    "Громова",
]

CITIES = [
    "Москва",
    "Санкт-Петербург",
    "Казань",
    "Екатеринбург",
    "Новосибирск",
    "Сочи",
    "Нижний Новгород",
    "Самара",
    "Ростов-на-Дону",
    "Краснодар",
    "Тюмень",
    "Уфа",
    "Калининград",
    "Владивосток",
    "Пермь",
]

MALE_BIOS = [
    "Люблю долгие прогулки по городу, хороший кофе и разговоры без спешки.",
    "Работаю в IT, по выходным бегаю, а вечером могу сорваться в новый ресторан.",
    "Ценю спокойствие, чувство юмора и людей, с которыми легко быть собой.",
    "Собираю плейлисты под любое настроение и умею планировать спонтанные поездки.",
    "Иногда выбираю между тренировкой, театром и билетом в новый город.",
    "За уютные завтраки, живые разговоры и красивые маршруты без навигатора.",
    "Люблю горы, джаз, книги и людей, которые умеют удивлять без лишнего шума.",
    "Могу полчаса выбирать десерт, зато с фильмом и музыкой определяюсь быстро.",
    "Серьезный в делах, легкий в общении, особенно если рядом вкусная еда.",
    "Уважаю инициативу, искренность и планы, которые неожиданно становятся лучшими.",
]

FEMALE_BIOS = [
    "Люблю уютные завтраки, долгие прогулки и людей, которые умеют слушать.",
    "Работаю в digital, обожаю спонтанные поездки и всегда знаю, где лучший десерт.",
    "За теплые разговоры, умный юмор и планы, которые рождаются в последний момент.",
    "Могу обсуждать книги, путешествия и новые места до поздней ночи.",
    "Люблю йогу, красивые выставки и вечера, которые заканчиваются прогулкой.",
    "Собираю идеи для маленьких путешествий и верю, что химия важнее идеальности.",
    "Ценю глубину, мягкость и людей, с которыми спокойно уже через пять минут.",
    "Умею работать быстро, отдыхать красиво и вдохновляться простыми вещами.",
    "Люблю живую музыку, кофе навынос и честные разговоры без масок.",
    "Мечтаю чаще видеть море, находить новые любимые места и близких по духу людей.",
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
        "id": "male-11",
        "key": "seed-avatars/male-11.jpg",
        "url": "https://images.pexels.com/photos/614810/pexels-photo-614810.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-12",
        "key": "seed-avatars/male-12.jpg",
        "url": "https://images.pexels.com/photos/220453/pexels-photo-220453.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-13",
        "key": "seed-avatars/male-13.jpg",
        "url": "https://images.pexels.com/photos/91227/pexels-photo-91227.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-14",
        "key": "seed-avatars/male-14.jpg",
        "url": "https://images.pexels.com/photos/2379004/pexels-photo-2379004.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-15",
        "key": "seed-avatars/male-15.jpg",
        "url": "https://images.pexels.com/photos/2182970/pexels-photo-2182970.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-16",
        "key": "seed-avatars/male-16.jpg",
        "url": "https://images.pexels.com/photos/936117/pexels-photo-936117.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-17",
        "key": "seed-avatars/male-17.jpg",
        "url": "https://images.pexels.com/photos/1043474/pexels-photo-1043474.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-18",
        "key": "seed-avatars/male-18.jpg",
        "url": "https://images.pexels.com/photos/1704488/pexels-photo-1704488.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-19",
        "key": "seed-avatars/male-19.jpg",
        "url": "https://images.pexels.com/photos/1468379/pexels-photo-1468379.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-20",
        "key": "seed-avatars/male-20.jpg",
        "url": "https://images.pexels.com/photos/1681010/pexels-photo-1681010.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-21",
        "key": "seed-avatars/male-21.jpg",
        "url": "https://images.pexels.com/photos/1516680/pexels-photo-1516680.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-22",
        "key": "seed-avatars/male-22.jpg",
        "url": "https://images.pexels.com/photos/842567/pexels-photo-842567.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-23",
        "key": "seed-avatars/male-23.jpg",
        "url": "https://images.pexels.com/photos/1680172/pexels-photo-1680172.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-24",
        "key": "seed-avatars/male-24.jpg",
        "url": "https://images.pexels.com/photos/1222271/pexels-photo-1222271.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "male-25",
        "key": "seed-avatars/male-25.jpg",
        "url": "https://images.pexels.com/photos/1300402/pexels-photo-1300402.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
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
    {
        "id": "female-11",
        "key": "seed-avatars/female-11.jpg",
        "url": "https://images.pexels.com/photos/774909/pexels-photo-774909.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-12",
        "key": "seed-avatars/female-12.jpg",
        "url": "https://images.pexels.com/photos/415829/pexels-photo-415829.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-13",
        "key": "seed-avatars/female-13.jpg",
        "url": "https://images.pexels.com/photos/1036623/pexels-photo-1036623.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-14",
        "key": "seed-avatars/female-14.jpg",
        "url": "https://images.pexels.com/photos/1382731/pexels-photo-1382731.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-15",
        "key": "seed-avatars/female-15.jpg",
        "url": "https://images.pexels.com/photos/1130626/pexels-photo-1130626.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-16",
        "key": "seed-avatars/female-16.jpg",
        "url": "https://images.pexels.com/photos/1181686/pexels-photo-1181686.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-17",
        "key": "seed-avatars/female-17.jpg",
        "url": "https://images.pexels.com/photos/1542085/pexels-photo-1542085.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-18",
        "key": "seed-avatars/female-18.jpg",
        "url": "https://images.pexels.com/photos/1239291/pexels-photo-1239291.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-19",
        "key": "seed-avatars/female-19.jpg",
        "url": "https://images.pexels.com/photos/1858175/pexels-photo-1858175.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-20",
        "key": "seed-avatars/female-20.jpg",
        "url": "https://images.pexels.com/photos/1468378/pexels-photo-1468378.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-21",
        "key": "seed-avatars/female-21.jpg",
        "url": "https://images.pexels.com/photos/733872/pexels-photo-733872.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-22",
        "key": "seed-avatars/female-22.jpg",
        "url": "https://images.pexels.com/photos/1386604/pexels-photo-1386604.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-23",
        "key": "seed-avatars/female-23.jpg",
        "url": "https://images.pexels.com/photos/1845534/pexels-photo-1845534.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-24",
        "key": "seed-avatars/female-24.jpg",
        "url": "https://images.pexels.com/photos/1758144/pexels-photo-1758144.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
    {
        "id": "female-25",
        "key": "seed-avatars/female-25.jpg",
        "url": "https://images.pexels.com/photos/1065084/pexels-photo-1065084.jpeg?auto=compress&cs=tinysrgb&w=900&h=1200&fit=crop",
    },
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument(
        "--output",
        type=Path,
        default=BASE_DIR / "src" / "infrastructure" / "bootstrap" / "demo_users_data.json",
    )
    return parser.parse_args()


async def collect_in_bank_ids(count: int) -> list[str]:
    settings = Settings()  # pyright: ignore[reportCallIssue]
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
    rng = random.Random(20260316)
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
                "age": rng.randint(20, 39),
                "city": city,
                "email": f"seed.user.{index:04d}@example.com",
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
        json.dump(payload, output_file, ensure_ascii=False, indent=2)
        output_file.write("\n")


if __name__ == "__main__":
    main()
