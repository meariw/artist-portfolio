"""Вспомогательные функции для API-тестов."""

from rest_framework import status


def assert_artwork_results(test_case, response, expected_ids):
    """Проверяет статус ответа, количество и состав работ."""
    test_case.assertEqual(response.status_code, status.HTTP_200_OK)
    test_case.assertEqual(response.data["count"], len(expected_ids))

    actual_ids = [
        item["id"] for item in response.data["results"]
    ]

    test_case.assertCountEqual(actual_ids, expected_ids)
