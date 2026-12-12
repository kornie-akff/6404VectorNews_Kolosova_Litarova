from db.connect import engine, SessionLocal
from db.models import Base, Role
from db.data_for_demo import seed_all


def init_db():
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as session:
        if session.query(Role).first() is None:
            seed_all(session)
            print("Тестовые данные добавлены.")
        else:
            print("База уже содержит данные. Наполнение пропущено.")


if __name__ == "__main__":
    init_db()