from abc import ABC, abstractmethod

import psycopg2


class BaseDBManager(ABC):
    """Абстрактный базовый класс для представления всех менеджеров базы данных."""

    @abstractmethod
    def _get_connection_database(self) -> psycopg2.extensions.connection | None:
        """
        Абстрактный метод класса BaseDBManager для открытия соединения с базой данных.
        :return: psycopg2.extensions.connection | None
        """

        pass
