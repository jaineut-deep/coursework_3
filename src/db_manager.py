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

        self.__user = user
        self.__password = password
        self.__host = host
        self.__port = port
        self.__dbname = dbname

    def get_connection_database(self) -> psycopg2.extensions.connection | None:
        """
        Метод для открытия соединения с базой данных.
        :return: psycopg2.extensions.connection | None
        """

        conn = psycopg2.connect(
            user=self.__user,
            password=self.__password,
            host=self.__host,
            port=self.__port,
            dbname=self.__dbname
        )
        return conn

    def get_companies_and_vacancies_count(self) -> DataFrame | None:
        """
        Метод для получения списка всех компаний и количество вакансий у каждой компании.
        :return: str | None
        """

        conn = self.get_connection_database()

        try:
            with conn:
                with conn.cursor() as cur:
                    cur.execute("""
                    SELECT employers.employer, \
                    count(vacancies.vacancy) AS count_of_vacancies \
                    FROM employers JOIN vacancies \
                    ON employers.employer_id = vacancies.employer_id \
                    GROUP BY employer;
                    """)
                    count_vacancies = cur.fetchall()
                    count_vacancies_dataframe = pd.DataFrame(
                        data=count_vacancies, columns=[title[0] for title in cur.description]
                    )
                    return count_vacancies_dataframe

        finally:
            conn.close()
