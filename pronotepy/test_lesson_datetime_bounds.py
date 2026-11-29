import unittest
from datetime import date, datetime, timezone
from unittest.mock import MagicMock

from .clients import Client


class TestLessonDatetimeBounds(unittest.TestCase):
    def setUp(self) -> None:
        self.client = MagicMock(spec=Client)
        self.client.parametres_utilisateur = {"dataSec": {"data": {"ressource": {}}}}
        self.client.get_week.return_value = 1
        self.client.post.return_value = {
            "dataSec": {
                "data": {
                    "ListeCours": [
                        {
                            "N": str(hour),
                            "DateDuCours": {"V": f"30/11/2026 {hour:02}:00:00"},
                            "DateDuCoursFin": {"V": f"30/11/2026 {hour:02}:50:00"},
                            "ListeContenus": {"V": []},
                        }
                        for hour in (10, 11, 12)
                    ]
                }
            }
        }

    def test_datetime_range_preserves_both_times(self) -> None:
        lessons = Client.lessons(
            self.client, datetime(2026, 11, 30, 10, 30), datetime(2026, 11, 30, 11, 30)
        )

        self.assertEqual([lesson.start.hour for lesson in lessons], [11])

    def test_datetime_without_end_includes_rest_of_day(self) -> None:
        lessons = Client.lessons(self.client, datetime(2026, 11, 30, 10, 30))

        self.assertEqual([lesson.start.hour for lesson in lessons], [11, 12])

    def test_date_without_end_includes_whole_day(self) -> None:
        lessons = Client.lessons(self.client, date(2026, 11, 30))

        self.assertEqual([lesson.start.hour for lesson in lessons], [10, 11, 12])

    def test_explicit_date_end_starts_at_midnight(self) -> None:
        day = date(2026, 11, 30)

        self.assertEqual(Client.lessons(self.client, day, day), [])

    def test_timezone_aware_bounds_keep_date_only_behavior(self) -> None:
        start = datetime(2026, 11, 30, 10, 30, tzinfo=timezone.utc)
        end = datetime(2026, 11, 30, 11, 30, tzinfo=timezone.utc)

        self.assertEqual(Client.lessons(self.client, start, end), [])
