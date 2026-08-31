from src.db_manager import DBManager
from utils.sparse_data import create_tables, database_name, database_params, fill_up_tables, get_reform_vacancies


def main() -> str | None:
    """
    Функция для взаимодействия с пользователем, использующая вспомогательные функции и кастомный класс для получения
    сведений по вакансиям из БД.
    :return: str | None
    """

    create_tables()
    vacancies_collection = get_reform_vacancies()
    fill_up_tables(vacancies_collection)
    database_profile = DBManager(
        user=database_params.get("user", ""),  # type: ignore
        password=database_params.get("password", ""),  # type: ignore
        host=database_params.get("host", ""),  # type: ignore
        port=database_params.get("port", ""),  # type: ignore
        dbname=database_name.get("dbname", ""),  # type: ignore
    )

    greeting = """
    Привет! Эта программа поможет найти интересные вакансии в базе данных. Пожалуйста,
    выберите интересующий вас запрос в БД:\n"""
    offered_choice = """
    1. Получить список всех компаний и количество вакансий у каждой компании.
    2. Получить данные по вакансиям всех работодателей, имеющихся в БД.
    3. Получить среднюю зарплату по всем вакансиям работодателей из БД.
    4. Получить список всех вакансий, у которых зарплата выше средней по всем вакансиям.
    5. Получить список вакансий, в названии которых есть указанные слова (поиск).
    6. Выход из программы.
    """
    print(greeting)

    while True:
        print(offered_choice)
        applicant_choice = input("Номер запроса: ")
        if not applicant_choice.isdigit():
            print("Необходимо ввести число.")
        elif not any(str(x) == applicant_choice for x in range(1, 7)):
            print("Ввод за пределами возможных значений.")
        elif applicant_choice == "6":
            print("Хорошего дня!")
            break
        elif applicant_choice == "5":
            vacancy_keywords = input("Укажите ключевые слова через пробел для поиска: ")
            vacancy_keyword_list = vacancy_keywords.lower().strip().split()
            vacancy_format_list = [("%" + x + "%") for x in vacancy_keyword_list]
            trend_vacancies = database_profile.get_vacancies_with_keyword(vacancy_format_list)
            print(trend_vacancies)
        elif applicant_choice == "4":
            gainful_vacancies = database_profile.get_vacancies_with_higher_salary()
            print(gainful_vacancies)
        elif applicant_choice == "3":
            avg_salary = database_profile.get_avg_salary()
            print(f"Средняя зарплата по всем вакансиям в базе данных: {avg_salary:.2f} руб.")
        elif applicant_choice == "2":
            all_vacancies = database_profile.get_all_vacancies()
            print(all_vacancies)
        elif applicant_choice == "1":
            synoptic_vacancies = database_profile.get_companies_and_vacancies_count()
            print(synoptic_vacancies)
    return None


if __name__ == "__main__":
    print(main())
