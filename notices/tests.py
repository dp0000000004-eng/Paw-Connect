from django.test import SimpleTestCase


class NoticesAppTests(SimpleTestCase):
    def test_app_modules_import(self):
        from notices import models, urls, views

        self.assertIsNotNone(models)
        self.assertIsNotNone(urls)
        self.assertIsNotNone(views)
