import os
import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from utils.api_vacancies import get_vacc_api


def get_reform_vacancies() -> list[dict]:
    """
    Функция обрабатывает данные, полученные из ответа на запрос API-Mock() hh.ru из модуля api_vacancies
    :return: list[dict]
    """

    vacc_data_dict = get_vacc_api()
    vacc_list = vacc_data_dict.get("items", [])

    employer_set = set()
    for vacc in vacc_list:
        employer_set.add(vacc.get("employer").get("name"))

    employers_list = sorted(employer_set)[:10]
    chosen_vac = [x for x in vacc_list if x.get("employer").get("name") in iter(employers_list)]
    reform_vac_list = list(map(lambda x: get_select_dict(x), chosen_vac))
    reform_vac_list.sort(key=lambda x: (x.get("employer"), x.get("name")))

    return reform_vac_list


def create_tables() -> None:
    """
    Функция создает базу данных и необходимые таблицы для работы с вакансиями.
    :return: None
    """

    load_dotenv()

    database_params = {
        "user": os.getenv("USER_DB"),
        "password": os.getenv("PASSWORD_DB"),
        "host": os.getenv("HOST"),
        "port": os.getenv("PORT")
    }

    conn = psycopg2.connect(**database_params)

    try:
        conn.set_session(autocommit=True)
        cur = conn.cursor()
        cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (os.getenv("DB_NAME"),))
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(os.getenv("DB_NAME"))))
        cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(os.getenv("DB_NAME"))))
    finally:
        conn.close()

    connection_two = psycopg2.connect(**database_params, dbname=os.getenv("DB_NAME"))

    try:
        with connection_two:
            with connection_two.cursor() as cur:
                cur.execute("""CREATE TABLE employers
                (
                    employer_id serial PRIMARY KEY,
                    employer varchar(30) NOT NULL
                );
                """)
                cur.execute("""CREATE TABLE vacancies
                (
                    vacancy_id serial PRIMARY KEY,
                    vacancy varchar(50) NOT NULL,
                    employer_id int,
                    employer varchar(30) NOT NULL,
                    salary_from int NOT NULL,
                    salary_to int NOT NULL,
                    alternate_url varchar(100)
                );
                ALTER TABLE vacancies \
                ADD CONSTRAINT fk_vacancies_employers \
                FOREIGN KEY(employer_id) \
                REFERENCES employers(employer_id);
                """)
    finally:
        connection_two.close()


def get_select_dict(vacc: dict) -> dict:
    """
    Функция принимает словарь с данными о вакансии, для выборки в другой словарь.
    :param vacc: dict
    :return: dict
    """

    select_dict = {
            "employer": vacc.get("employer").get("name"), "name": vacc.get("name"),
            "salary_from": vacc.get("salary").get("from"), "salary_to": vacc.get("salary").get("to"),
            "alternate_url": vacc.get("alternate_url")
        }
    return select_dict
