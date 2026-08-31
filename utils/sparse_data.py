import os
from typing import Any

import psycopg2
from dotenv import load_dotenv
from psycopg2 import sql
from psycopg2.extras import execute_values

from utils.api_vacancies import get_vacc_api

load_dotenv()
database_name = {"dbname": os.getenv("DB_NAME")}
database_params = {
    "user": os.getenv("USER_DB"),
    "password": os.getenv("PASSWORD_DB"),
    "host": os.getenv("HOST"),
    "port": os.getenv("PORT"),
}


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

    dbname = database_name["dbname"]
    if dbname is None:
        raise RuntimeError("Имя базы данных отсутствует...")

    conn = psycopg2.connect(
        user=database_params["user"],
        password=database_params["password"],
        host=database_params["host"],
        port=database_params["port"],
    )

    try:
        conn.set_session(autocommit=True)
        cur = conn.cursor()
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS {}").format(sql.Identifier(dbname)))
        cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
    finally:
        conn.close()

    connection_two = psycopg2.connect(
        user=database_params["user"],
        password=database_params["password"],
        host=database_params["host"],
        port=database_params["port"],
        dbname=database_name["dbname"],
    )

    try:
        with connection_two:
            with connection_two.cursor() as cur:
                cur.execute("""CREATE TABLE employers
                (
                    employer_id serial PRIMARY KEY,
                    employer varchar(30) NOT NULL UNIQUE
                );
                """)
                connection_two.commit()
                cur.execute("""CREATE TABLE vacancies
                (
                    vacancy_id serial PRIMARY KEY,
                    vacancy varchar(50) NOT NULL,
                    employer_id int,
                    salary_from int NOT NULL,
                    salary_to int NOT NULL,
                    alternate_url varchar(100)
                );
                ALTER TABLE vacancies \
                ADD CONSTRAINT fk_vacancies_employers \
                FOREIGN KEY(employer_id) \
                REFERENCES employers(employer_id);
                """)
                connection_two.commit()
    finally:
        connection_two.close()


def fill_up_tables(vacancy_list: list[dict]) -> None:
    """
    Функция заполняет таблицы базы данных сведениями с hh.ru о работодателях и их вакансиях.
    :return: None
    """

    organization_set = set([x.get("employer") for x in vacancy_list])
    employers_unique_list = list(organization_set)
    employers_unique_list.sort()

    conn = psycopg2.connect(
        user=database_params["user"],
        password=database_params["password"],
        host=database_params["host"],
        port=database_params["port"],
        dbname=database_name["dbname"],
    )

    try:
        with conn:
            with conn.cursor() as cur:
                execute_values(
                    cur,
                    """
                    INSERT INTO employers (employer) VALUES %s
                    """,
                    [(value,) for value in employers_unique_list],
                )
                conn.commit()
                execute_values(
                    cur,
                    """
                    INSERT INTO vacancies (vacancy, employer_id, salary_from, salary_to, alternate_url) \
                    SELECT input.vacancy_name, \
                        employers.employer_id, \
                        input.salary_low, \
                        input.salary_high, \
                        input.alternate_link \
                    FROM (VALUES %s) AS input(
                        vacancy_name, \
                        employer_name, \
                        salary_low, \
                        salary_high, \
                        alternate_link \
                    )
                    JOIN employers ON employers.employer = input.employer_name
                    """,
                    vacancy_list,
                    template="(%(name)s, %(employer)s, %(salary_from)s, %(salary_to)s, %(alternate_url)s)",
                )
                conn.commit()
    finally:
        conn.close()


def get_select_dict(vacc: dict[Any, dict[Any, str]]) -> dict:
    """
    Функция принимает словарь с данными о вакансии, для выборки в другой словарь.
    :param vacc: dict[Any, dict[Any, str]]
    :return: dict
    """

    select_dict = {
        "employer": vacc.get("employer", {}).get("name", ""),
        "name": vacc.get("name"),
        "salary_from": vacc.get("salary", {}).get("from", ""),
        "salary_to": vacc.get("salary", {}).get("to", ""),
        "alternate_url": vacc.get("alternate_url"),
    }
    return select_dict
