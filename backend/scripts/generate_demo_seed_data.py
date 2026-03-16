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

MALE_AVATAR_URLS = [
    "https://avatars.mds.yandex.net/i?id=a1fe2bc399f6185afbff548c3fc5999d720b3c0f-8244093-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=3816087eb519f75f8e1603199bbc7405a1ee0ab4-4054771-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=413d5b1de27df9d3a416ede69643720d39f883fb-10933192-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=050f5b04d63dd4b0767fba6ba8c5f3387c228773-16444048-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=c04e1b4008ec9a3c52fa8b807122528b14158e78-5858314-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=c6ccd266f30a31a857aa8deef3e062d8d9d2b872-5101755-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=abc59b6445db635db15b8afa49bf21b3d236f826-10229772-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=f513c3456b1728fc1cd07147f01540ace735f07b-4275699-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=ab08f2e8aeedddb98e31382ccc8cf4cdc9c5e932-9161202-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=d3438536d60eb1438a8e21f64d5d3a795fd76a17-5008775-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=57ab25ef9e27e7bd6ce399f33671fb8b10fa21f3-17508343-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=4b57c34db7d3eb0ad08354024f2884be4c5f5361-5747194-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=17776d35765fb60919c5adb6b77e53e291d7ec25-4149382-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=7846a7ae08038c0ff8baebae2047a2d43899576e-4569669-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=ce1e3782e892799a257d5a1e4050fa53d78f26fd-12920410-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=48be924ab3eb418c8420f0dd42c4b1142ea5fe02-2454879-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=f407f2210ce228e71dce08c233c610de9ba07acf-3824532-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=c3e6f7a7a606cdef5281b53546c1ab0655f8801e-4097587-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=d3d05107ab1a9b789b9fdaa61fbf7d1f50c9eda3-13104117-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=b609204f3abaef698440dcb3105d3dd3c828500e-5865233-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=2932714aadec85453c3d021d1cae48fcbcb9c7b5-3703415-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=98b9e5f506900fb799867dac1055163e4b8b79c5-8245560-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=1a87a0f9d127182f4132c73c6e0cad09a562fabd-16498523-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=d0aca61f5ba836b9de64e74b9253270df251c3fa-7761117-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=8fcb5ff7ab2780a0152f8633ea55404743ce01f6-5234954-images-thumbs&n=13",
]

FEMALE_AVATAR_URLS = [
    "https://avatars.mds.yandex.net/i?id=d079c8bd3afa3b5847265b0c9f8dc8ec35f96daf-4377564-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=a19988dc9ac0f40fb9c0a414bf049634a38e362d-5650958-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=4676a4ea5398275fe56e8f849d178bc9453e0168-4080060-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=31e99ae30aa2eba6e5738017850015572cbcb294-10636511-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=a8cd431fdb155dabbd99789da1ddd188dcc33e03-3530254-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=989ab662025b2462dbbf8e5106102aa52671a7e7-5211841-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=e73c69c6cbf46cbf01955d342cf5d1c03c59445c-9107065-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=6f4435422d880ae458aa1f9bde8e8e9c5285959c-4884623-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=4ef885c38ecaf24bae522d46cc92966f7ef7d431-4080474-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=ba64fb399b2d00bf549f9a1c3602bd7fda40ec29-7761820-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=f767ba1eb05c098c40208cb60b2bc013abcff22b-5305509-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=eaf2a7237900a4cfdc4f125d54a5a1d40801f262-12537873-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=f3edd86bbb9e832ef57c2c72b0afb1f94892061d-7755608-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=fa859eaa38651fc1b1f482936a44913e6be08055-4546420-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=c625225cc2f676ddbbf3c6adc3ac66434291c69b-12714644-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=e63e5c187fcd836853ad0fab025dc72e73c4abca-9847927-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=24cb48d4ca27b1dd7353022666f9f29c96754216-5008975-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=26283c6c3c1b36ccc436f0814c4486d12c3fef3d-4373887-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=7adfd7867afb4f139fde77b479da42d9354ba685-5274566-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=8b47dc459ee314427495cfc8acc5f086cb3b83a5-5234812-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=d3fe8c593681155f4473b985a86a3597e45cfa2e-11835812-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=736cd475dc7efaa177ff28534e50fa3fa2aa0fbb-16499386-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=1ded4f0ed6fa9874003217b44115f0cf5b907a32-4602151-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=4c751c5949cff0068577466da68879182df941bb-5179985-images-thumbs&n=13",
    "https://avatars.mds.yandex.net/i?id=1f053f12626c9d21ad454f7fce97c78b093567a0-5267277-images-thumbs&n=13",
]


def build_avatars() -> list[dict[str, str]]:
    avatars: list[dict[str, str]] = []
    for prefix, url_group in (("male", MALE_AVATAR_URLS), ("female", FEMALE_AVATAR_URLS)):
        for index, image_url in enumerate(url_group, start=1):
            avatars.append(
                {
                    "id": f"{prefix}-{index:02d}",
                    "key": f"seed-avatars-{prefix}-{index:02d}.jpg",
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
        avatar_pool = male_avatar_ids if is_male else female_avatar_ids
        photo_count = (index % 3) + 1
        avatar_ids = rng.sample(avatar_pool, k=photo_count)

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
                "avatar_ids": avatar_ids,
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
