from typing import Any

import pandas as pd
import psycopg2
from pandas import DataFrame

from src.primary_manager import BaseDBManager


class DBManager(BaseDBManager):
    """Класс для представления менеждеров базы данных."""

    def __init__(self, user: str, password: str, host: str, port: str, dbname: str) -> None:
        """
        Метод для инициализации экземпляра класса DBManager. Задаем значения атрибутам экземпляра.
        :param user: str
        :param password: str
        :param host: str
        :param port: str
        :param dbname: str
        """

        if any(x is None for x in [user, password, host, port, dbname]):
            raise ValueError("Указаны недопустимые значения параметров(а) для подключения к базе данных")
        self.__user = user
        self.__password = password
        self.__host = host
        self.__port = port
        self.__dbname = dbname

    def _get_connection_database(self) -> psycopg2.extensions.connection | None:
        """
        Метод для открытия соединения с базой данных.
        :return: psycopg2.extensions.connection | None
        """

        conn = psycopg2.connect(
            user=self.__user, password=self.__password, host=self.__host, port=self.__port, dbname=self.__dbname
        )
        return conn

    def get_companies_and_vacancies_count(self) -> DataFrame | None:
        """
        Метод для получения списка всех компаний и количество вакансий у каждой компании.
        :return: DataFrame | None
        """

        conn = self._get_connection_database()
        if conn is None:
            raise ConnectionError("Не удалось подключиться к базе данных")

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                    SELECT employers.employer, count(vacancies.vacancy) AS count_of_vacancies
                    FROM employers JOIN vacancies
                    ON employers.employer_id = vacancies.employer_id
                    GROUP BY employer;
                    """)
                    count_vacancies = cur.fetchall()
                    description = cur.description

                    assert description is not None

                    count_vacancies_dataframe = pd.DataFrame(
                        data=count_vacancies, columns=[title[0] for title in description]
                    )
                    return count_vacancies_dataframe

        finally:
            conn.close()

    def get_all_vacancies(self) -> DataFrame | None:
        """
        Метод выводит данные по вакансиям всех работадателей в базе данных.
        :return: DataFrame | None
        """

        conn = self._get_connection_database()
        if conn is None:
            raise ConnectionError("Не удалось подключиться к базе данных")

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                    SELECT employers.employer, vacancies.vacancy, vacancies.salary_from, vacancies.salary_to,
                    vacancies.alternate_url
                    FROM employers JOIN vacancies ON employers.employer_id = vacancies.employer_id;
                    """)
                    all_vacancies = cur.fetchall()
                    description = cur.description

                    assert description is not None

                    pd.set_option({"display.max_columns": None, "display.width": None})
                    all_vacancies_dataframe = pd.DataFrame(
                        data=all_vacancies, columns=[title[0] for title in description]
                    )
                    return all_vacancies_dataframe

        finally:
            conn.close()

    def get_avg_salary(self) -> Any:
        """
        Метод выводит среднюю зарплату по всем вакансиям работодателей из базы данных.
        :return: Any
        """

        conn = self._get_connection_database()
        if conn is None:
            raise ConnectionError("Не удалось подключиться к базе данных")

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                    SELECT ROUND(AVG((salary_from + salary_to) / 2.0), 2)
                    FROM vacancies;
                    """)
                    avg_salary = cur.fetchall()
                    return avg_salary[0][0]

        finally:
            conn.close()

    def get_vacancies_with_higher_salary(self) -> DataFrame | None:
        """
        Метод выводит список всех вакансий, у которых зарплата выше средней по всем вакансиям.
        :return: DataFrame | None
        """

        conn = self._get_connection_database()
        if conn is None:
            raise ConnectionError("Не удалось подключиться к базе данных")
        salary_average = self.get_avg_salary()

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                    SELECT vacancies.vacancy, ROUND(((vacancies.salary_from + vacancies.salary_to) / 2.0), 2)
                    AS salary_avg, vacancies.alternate_url, employers.employer
                    FROM employers JOIN vacancies ON employers.employer_id = vacancies.employer_id
                    WHERE ((salary_from + salary_to) / 2.0) > %s;
                    """,
                        (salary_average,),
                    )
                    higher_salary = cur.fetchall()
                    description = cur.description

                    assert description is not None

                    pd.set_option({"display.width": None, "display.max_columns": None})
                    columns_titles = [column[0] for column in description]
                    higher_salary_dataframe = pd.DataFrame(data=higher_salary, columns=columns_titles)
                    return higher_salary_dataframe

        finally:
            conn.close()

    def get_vacancies_with_keyword(self, words_list: list[str]) -> DataFrame:
        """
        Метод выводит список только тех вакансий, в названии которых есть переданные в метод слова.
        :param words_list: list[str]
        :return: DataFrame
        """

        conn = self._get_connection_database()
        if conn is None:
            raise ConnectionError("Не удалось подключиться к базе данных")

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                    SELECT * FROM vacancies
                    WHERE lower (vacancies.vacancy) LIKE ANY (%s);
                    """,
                        (words_list,),
                    )
                    keyword_vacancies = cur.fetchall()
                    description = cur.description

                    assert description is not None

                    pd.set_option(
                        {
                            "display.width": None,
                            "display.max_columns": None,
                        }
                    )
                    column_titles = [column[0] for column in description]
                    keyword_vacancies_dataframe = pd.DataFrame(data=keyword_vacancies, columns=column_titles)
                    return keyword_vacancies_dataframe

        finally:
            conn.close()
