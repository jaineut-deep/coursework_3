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
