# Добавляем данные в БД для демонстрации работы

from sqlalchemy.orm import Session
from db import crud


def seed_all(session: Session) -> dict:
    """ Наполнение БД тестовыми данными в виде словаря """
    
    # Роли
    admin = crud.create_role(session, "admin")
    reader = crud.create_role(session, "reader")

    # Пользователи 

    user_sveta = crud.create_user( 
        session,
        username = "Sveta",
        email = "SvetaCats@mail.ru",
        password = "palitra",
        role_id = admin.role_id,
    )
    user_nastya = crud.create_user( 
        session,
        username = "Nastya",
        email = "nastyaNCTshka@gmail.com",
        password = "iwanttotailand",
        role_id = admin.role_id,
    )
    user_yura = crud.create_user( 
        session,
        username = "Yura",
        email = "YuriiDolgov@gmail.com",
        password = "Feder",
        role_id = admin.role_id,
    )
    user_artem = crud.create_user( 
        session,
        username = "Artem",
        email = "privet_artem@mail.ru",
        password = "arbuz",
        role_id = reader.role_id,
    )
    user_egor = crud.create_user( 
        session,
        username = "Egor",
        email = "egor@mail.ru",
        password = "123",
        role_id = reader.role_id,
    )
    user_natasha = crud.create_user( 
        session,
        username = "Natasha",
        email = "dino@gmail.com",
        password = "qwerty",       
        role_id = reader.role_id,
    )
    user_katya = crud.create_user( 
        session,
        username = "Katya",
        email = "katya_photo@mail.ru",
        password = "hanjisung2000",
        role_id = reader.role_id,
    )
    user_victoria = crud.create_user(
        session,
        username = "Victoria",
        email = "murrr@yandex.ru",
        password = "ppp789",
        role_id = reader.role_id,
    )

    # Теги

    tag_health = crud.create_tag(session, "health")
    tag_books = crud.create_tag(session, "books")
    tag_space = crud.create_tag(session, "space")
    tag_fashion = crud.create_tag(session, "fashion")
    tag_music = crud.create_tag(session, "music")

    # Статьи (автор — админ)

    article_1 = crud.create_article(
        session,
        article_title = "Новым Дозорам быть",
        content = "Сергей Лукьяненко планирует написать продолжение культового цикла о Дозорах",
        author_id = user_sveta.user_id,
        tag_ids=[tag_books.tag_id]
    )
    article_2 = crud.create_article(
        session,
        article_title = "Что происходит с человеком в космосе",
        content = "Как изменение физических условий влияет на работу человеческого организма",
        author_id = user_yura.user_id,
        tag_ids=[tag_health.tag_id, tag_space.tag_id]
    )
    article_3 = crud.create_article(
        session,
        article_title = "Мода в СССР",
        content = "Юлия Папушина в своей новой книге Мода в стране дефицита изучила ...",
        author_id = user_sveta.user_id,
        tag_ids=[tag_books.tag_id, tag_fashion.tag_id]
    )
    article_4 = crud.create_article(
        session,
        article_title = "Оливер Три разбился на вертолёте – или нет: фанаты заподозрили кумира в обмане",
        content = "Новость о гибели Оливера Три потрясла многочисленных поклонников по всему миру",
        author_id = user_nastya.user_id,
        tag_ids=[tag_music.tag_id]
    )
    article_5 = crud.create_article(
        session,
        article_title="Как музыка влияет на эмоциональное состояние человека",
        content="Исследование влияния музыкальных произведений на настроение, стресс и психологическое состояние человека.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_health.tag_id, tag_music.tag_id]
    )
    article_6 = crud.create_article(
        session,
        article_title="Научная фантастика: книги, предсказавшие будущее",
        content="Обзор литературных произведений, авторы которых предвидели развитие технологий и освоение космоса.",
        author_id=user_nastya.user_id,
        tag_ids=[tag_books.tag_id, tag_space.tag_id]
    )
    article_7 = crud.create_article(
        session,
        article_title="История космической моды: от скафандров до подиумов",
        content="Как достижения космической отрасли повлияли на дизайнеров одежды и современные модные тенденции.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_space.tag_id, tag_fashion.tag_id]
    )
    article_8 = crud.create_article(
        session,
        article_title="Сон и его влияние на память и обучение",
        content="Почему полноценный сон необходим для усвоения информации, формирования памяти и поддержания здоровья.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_health.tag_id, tag_books.tag_id]
    )
    article_9 = crud.create_article(
        session,
        article_title="Как менялась музыкальная культура в XX веке",
        content="История развития музыкальных направлений и их взаимосвязь с модой и общественными изменениями.",
        author_id=user_nastya.user_id,
        tag_ids=[tag_music.tag_id, tag_fashion.tag_id]
    )
    article_10 = crud.create_article(
        session,
        article_title="Можно ли вырастить растения на Марсе?",
        content="Перспективы выращивания растений на Марсе, особенности местной среды и влияние космических условий на живые организмы.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_space.tag_id, tag_health.tag_id]
    )
    article_11 = crud.create_article(
        session,
        article_title="Самые популярные литературные жанры современности",
        content="Обзор современных литературных жанров, читательских предпочтений и тенденций книжного рынка.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_books.tag_id]
    )
    article_12 = crud.create_article(
        session,
        article_title="Эволюция уличной моды и её влияние на общество",
        content="Как музыкальные субкультуры повлияли на развитие уличного стиля и формирование модных тенденций.",
        author_id=user_nastya.user_id,
        tag_ids=[tag_fashion.tag_id, tag_music.tag_id]
    )
    article_13 = crud.create_article(
        session,
        article_title="Влияние микрогравитации на организм космонавтов",
        content="Как длительное пребывание в космосе влияет на мышцы, кости, сердечно-сосудистую систему и здоровье человека.",
        author_id=user_yura.user_id,
        tag_ids=[tag_space.tag_id, tag_health.tag_id]
    )
    article_14 = crud.create_article(
        session,
        article_title="Музыка в литературе: произведения, вдохновлённые мелодиями",
        content="Исследование взаимосвязи музыки и литературы, а также произведений, в которых музыкальные мотивы играют важную роль.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_books.tag_id, tag_music.tag_id]
    )
    article_15 = crud.create_article(
        session,
        article_title="Влияние классической музыки на концентрацию внимания",
        content="Исследование того, как классические музыкальные произведения могут влиять на внимание, продуктивность и способность человека сосредотачиваться.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_health.tag_id, tag_music.tag_id]
    )
    article_16 = crud.create_article(
        session,
        article_title="Космос в произведениях русских писателей",
        content="Обзор литературных произведений русских авторов, в которых исследуются темы космоса, освоения Вселенной и будущего человечества.",
        author_id=user_nastya.user_id,
        tag_ids=[tag_books.tag_id, tag_space.tag_id]
    )
    article_17 = crud.create_article(
        session,
        article_title="Экологичная мода: одежда из переработанных материалов",
        content="Как современные дизайнеры используют переработанные материалы и экологичные технологии для создания одежды и сокращения вреда окружающей среде.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_fashion.tag_id, tag_health.tag_id]
    )
    article_18 = crud.create_article(
        session,
        article_title="Как музыка меняет восприятие кино и литературы",
        content="Роль музыкального сопровождения в создании атмосферы, передаче эмоций и формировании впечатлений от художественных произведений.",
        author_id=user_nastya.user_id,
        tag_ids=[tag_music.tag_id, tag_books.tag_id]
    )
    article_19 = crud.create_article(
        session,
        article_title="Будущее космических путешествий и новые технологии",
        content="Перспективы развития космического туризма, создание новых аппаратов и влияние космических технологий на повседневную жизнь.",
        author_id=user_yura.user_id,
        tag_ids=[tag_space.tag_id, tag_fashion.tag_id]
    )
    article_20 = crud.create_article(
        session,
        article_title="Книги о здоровье, изменившие представление о человеке",
        content="Обзор научно-популярной литературы, посвящённой человеческому организму, здоровому образу жизни и достижениям медицины.",
        author_id=user_sveta.user_id,
        tag_ids=[tag_books.tag_id, tag_health.tag_id]
    )

    # Лайки Артёма
    crud.like_article(session, user_artem.user_id, article_1.article_id)
    crud.like_article(session, user_artem.user_id, article_3.article_id)
    crud.like_article(session, user_artem.user_id, article_5.article_id)
    crud.like_article(session, user_artem.user_id, article_7.article_id)
    crud.like_article(session, user_artem.user_id, article_9.article_id)
    crud.like_article(session, user_artem.user_id, article_12.article_id)
    crud.like_article(session, user_artem.user_id, article_16.article_id)
    crud.like_article(session, user_artem.user_id, article_18.article_id)

    # Лайки Егора
    crud.like_article(session, user_egor.user_id, article_1.article_id)
    crud.like_article(session, user_egor.user_id, article_2.article_id)
    crud.like_article(session, user_egor.user_id, article_4.article_id)
    crud.like_article(session, user_egor.user_id, article_6.article_id)
    crud.like_article(session, user_egor.user_id, article_8.article_id)
    crud.like_article(session, user_egor.user_id, article_10.article_id)
    crud.like_article(session, user_egor.user_id, article_13.article_id)
    crud.like_article(session, user_egor.user_id, article_20.article_id)

    # Лайки Наташи
    crud.like_article(session, user_natasha.user_id, article_1.article_id)
    crud.like_article(session, user_natasha.user_id, article_5.article_id)
    crud.like_article(session, user_natasha.user_id, article_6.article_id)
    crud.like_article(session, user_natasha.user_id, article_9.article_id)
    crud.like_article(session, user_natasha.user_id, article_11.article_id)
    crud.like_article(session, user_natasha.user_id, article_13.article_id)
    crud.like_article(session, user_natasha.user_id, article_15.article_id)
    crud.like_article(session, user_natasha.user_id, article_17.article_id)

    # Лайки Кати
    crud.like_article(session, user_katya.user_id, article_2.article_id)
    crud.like_article(session, user_katya.user_id, article_3.article_id)
    crud.like_article(session, user_katya.user_id, article_7.article_id)
    crud.like_article(session, user_katya.user_id, article_8.article_id)
    crud.like_article(session, user_katya.user_id, article_12.article_id)
    crud.like_article(session, user_katya.user_id, article_14.article_id)
    crud.like_article(session, user_katya.user_id, article_16.article_id)
    crud.like_article(session, user_katya.user_id, article_19.article_id)

    # Лайки Виктории
    crud.like_article(session, user_victoria.user_id, article_2.article_id)
    crud.like_article(session, user_victoria.user_id, article_3.article_id)
    crud.like_article(session, user_victoria.user_id, article_4.article_id)
    crud.like_article(session, user_victoria.user_id, article_5.article_id)
    crud.like_article(session, user_victoria.user_id, article_9.article_id)
    crud.like_article(session, user_victoria.user_id, article_10.article_id)
    crud.like_article(session, user_victoria.user_id, article_14.article_id)
    crud.like_article(session, user_victoria.user_id, article_18.article_id)
    crud.like_article(session, user_victoria.user_id, article_20.article_id)

    # Подписки на теги

    # Артём
    crud.subscribe_to_tag(session, user_artem.user_id, tag_music.tag_id)
    crud.subscribe_to_tag(session, user_artem.user_id, tag_fashion.tag_id)
    crud.subscribe_to_tag(session, user_artem.user_id, tag_space.tag_id)

    # Егор
    crud.subscribe_to_tag(session, user_egor.user_id, tag_books.tag_id)
    crud.subscribe_to_tag(session, user_egor.user_id, tag_space.tag_id)
    crud.subscribe_to_tag(session, user_egor.user_id, tag_health.tag_id)

    # Наташа
    crud.subscribe_to_tag(session, user_natasha.user_id, tag_health.tag_id)
    crud.subscribe_to_tag(session, user_natasha.user_id, tag_music.tag_id)
    crud.subscribe_to_tag(session, user_natasha.user_id, tag_books.tag_id)

    # Катя
    crud.subscribe_to_tag(session, user_katya.user_id, tag_music.tag_id)
    crud.subscribe_to_tag(session, user_katya.user_id, tag_fashion.tag_id)
    crud.subscribe_to_tag(session, user_katya.user_id, tag_books.tag_id)

    # Виктория
    crud.subscribe_to_tag(session, user_victoria.user_id, tag_books.tag_id)
    crud.subscribe_to_tag(session, user_victoria.user_id, tag_fashion.tag_id)
    crud.subscribe_to_tag(session, user_victoria.user_id, tag_health.tag_id)

    # Настройки уведомлений

    # Артём
    crud.set_notification(session, user_artem.user_id, tag_music.tag_id, True)
    crud.set_notification(session, user_artem.user_id, tag_fashion.tag_id, True)

    # Егор
    crud.set_notification(session, user_egor.user_id, tag_space.tag_id, True)

    # Наташа
    crud.set_notification(session, user_natasha.user_id, tag_health.tag_id, True)
    crud.set_notification(session, user_natasha.user_id, tag_books.tag_id, True)

    # Катя
    crud.set_notification(session, user_katya.user_id, tag_music.tag_id, True)

    # Виктория
    crud.set_notification(session, user_victoria.user_id, tag_books.tag_id, True)
    crud.set_notification(session, user_victoria.user_id, tag_fashion.tag_id, True)

    # Дезактивация
    # user_yura = crud.deactive_user(session, user_yura.user_id)

    return {
        "roles": {
            "admin": admin,
            "reader": reader
        },
        "users": {
            "Sveta": user_sveta,
            "Nastya": user_nastya,
            "Yura": user_yura,
            "Artem": user_artem,
            "Egor": user_egor,
            "Natasha": user_natasha,
            "Katya": user_katya,
            "Victoria": user_victoria
        },
        "tags": {
            "health": tag_health,
            "books": tag_books,
            "space": tag_space,
            "fashion": tag_fashion,
            "music": tag_music
        },
        "articles": {
            "a1": article_1,
            "a2": article_2,
            "a3": article_3,
            "a4": article_4,
            "a5": article_5,
            "a6": article_6,
            "a7": article_7,
            "a8": article_8,
            "a9": article_9,
            "a10": article_10,
            "a11": article_11,
            "a12": article_12,
            "a13": article_13,
            "a14": article_14,
            "a15": article_15,
            "a16": article_16,
            "a17": article_17,
            "a18": article_18,
            "a19": article_19,
            "a20": article_20
        }
    }

if __name__ == "__main__":
    from db.connect import engine, SessionLocal
    from db.models import Base
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind = engine)
    with SessionLocal() as session:
        data = seed_all(session)
        print("Data created")
        print("Roles:   ", list(data["roles"].keys()))
        print("Users:  ", list(data["users"].keys()))
        print("Tags:   ", list(data["tags"].keys()))
        print("Articles: ", list(data["articles"].keys()))