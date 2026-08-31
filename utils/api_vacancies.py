import json
import os
from typing import Any
from unittest.mock import Mock, patch

import requests

vacancies_path = os.path.dirname(os.path.dirname(__file__)) + "/data/hh_vacancies.json"


def get_vacc_api() -> Any:
    """
    Функция возвращает данные о вакансиях по API-Mock() с hh.ru
    :return: Any
    """

    hh_url = "https://api.hh.ru/vacancies"
    hh_headers = {
        "HH-User-Agent": "MyApp/1.0 (my-app-feedback@example.com)",
    }
    hh_params = {
        "per_page": 50,
        "page": 0,
    }

    requests.get(url=hh_url, params=hh_params, headers=hh_headers)
    with patch("requests.get", Mock()) as mock_data:
        with open(vacancies_path, "r", encoding="utf-8") as file:
            mock_data.json().return_value = json.load(file)
    vacc_api_data = mock_data.json().return_value

    return vacc_api_data
