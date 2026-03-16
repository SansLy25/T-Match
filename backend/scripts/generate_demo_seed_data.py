from __future__ import annotations

import argparse
import asyncio
import json
import random
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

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

MALE_AVATAR_TITLES = [
    "Ryan_Gosling",
    "Keanu_Reeves",
    "Tom_Hardy",
    "Henry_Cavill",
    "Chris_Hemsworth",
    "Robert_Pattinson",
    "Timothée_Chalamet",
    "Cillian_Murphy",
    "Pedro_Pascal",
    "Michael_B._Jordan",
    "Chris_Pine",
    "Sebastian_Stan",
    "Kit_Harington",
    "Jason_Momoa",
    "Jake_Gyllenhaal",
    "Chris_Pratt",
    "Austin_Butler",
    "Dev_Patel",
    "Zac_Efron",
    "Andrew_Garfield",
    "Theo_James",
    "Regé-Jean_Page",
    "Paul_Mescal",
    "Nicholas_Galitzine",
    "Joseph_Quinn",
]

FEMALE_AVATAR_TITLES = [
    "Margot_Robbie",
    "Scarlett_Johansson",
    "Ana_de_Armas",
    "Emma_Stone",
    "Zendaya",
    "Florence_Pugh",
    "Sydney_Sweeney",
    "Jenna_Ortega",
    "Anya_Taylor-Joy",
    "Gal_Gadot",
    "Lily_Collins",
    "Blake_Lively",
    "Dakota_Johnson",
    "Kristen_Stewart",
    "Natalie_Portman",
    "Emma_Watson",
    "Alexandra_Daddario",
    "Megan_Fox",
    "Jennifer_Lawrence",
    "Rachel_McAdams",
    "Selena_Gomez",
    "Dua_Lipa",
    "Adria_Arjona",
    "Phoebe_Dynevor",
    "Camila_Mendes",
]

WIKIPEDIA_THUMB_SIZE = 900


def _fetch_wikipedia_thumbnails(titles: list[str]) -> dict[str, str]:
    params = urlencode(
        {
            "action": "query",
            "format": "json",
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": str(WIKIPEDIA_THUMB_SIZE),
            "titles": "|".join(titles),
        }
    )
    request = Request(
        f"https://en.wikipedia.org/w/api.php?{params}",
        headers={"User-Agent": "prod-template-26 demo seed generator"},
    )
    with urlopen(request, timeout=30) as response:
        payload = json.load(response)

    image_urls: dict[str, str] = {}
    for page in payload["query"]["pages"].values():
        title = page.get("title")
        thumbnail = page.get("thumbnail", {})
        source = thumbnail.get("source")
        if isinstance(title, str) and isinstance(source, str):
            image_urls[title.replace(" ", "_")] = source
    return image_urls


def build_avatars() -> list[dict[str, str]]:
    titles = MALE_AVATAR_TITLES + FEMALE_AVATAR_TITLES
    image_urls = _fetch_wikipedia_thumbnails(titles)

    avatars: list[dict[str, str]] = []
    for prefix, title_group in (("male", MALE_AVATAR_TITLES), ("female", FEMALE_AVATAR_TITLES)):
        for index, title in enumerate(title_group, start=1):
            image_url = image_urls.get(title)
            if image_url is None:
                msg = f"Could not fetch thumbnail for Wikipedia page {title}"
                raise RuntimeError(msg)
            avatars.append(
                {
                    "id": f"{prefix}-{index:02d}",
                    "key": f"seed-avatars/{prefix}-{index:02d}.jpg",
                    "url": image_url,
                }
            )

    return avatars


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


def build_users(in_bank_ids: list[str], avatars: list[dict[str, str]]) -> list[dict[str, object]]:
    rng = random.Random(20260316)
    users: list[dict[str, object]] = []
    male_avatar_ids = [avatar["id"] for avatar in avatars if avatar["id"].startswith("male-")]
    female_avatar_ids = [avatar["id"] for avatar in avatars if avatar["id"].startswith("female-")]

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
    avatars = build_avatars()
    payload = {
        "avatars": avatars,
        "users": build_users(in_bank_ids, avatars),
    }

    with args.output.open("w", encoding="utf-8") as output_file:
        json.dump(payload, output_file, ensure_ascii=False, indent=2)
        output_file.write("\n")


if __name__ == "__main__":
    main()
