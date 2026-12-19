import json
import os
import tempfile

from django.test import TestCase, override_settings


NEWS = [
    {
        'created': '2020-02-22 16:40:00',
        'text': 'A new star appeared in the sky.',
        'title': 'A star is born',
        'link': 9234732,
    },
    {
        'created': '2020-02-09 14:15:10',
        'text': 'Text of the news 1',
        'title': 'News 1',
        'link': 1,
    },
    {
        'created': '2020-02-10 14:15:10',
        'text': 'Text of the news 2',
        'title': 'News 2',
        'link': 2,
    },
]


class NewsPortalTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.news_path = os.path.join(self.tmp.name, 'news.json')
        with open(self.news_path, 'w', encoding='utf-8') as file:
            json.dump(NEWS, file)
        self.override = override_settings(NEWS_JSON_PATH=self.news_path)
        self.override.enable()

    def tearDown(self):
        self.override.disable()
        self.tmp.cleanup()

    def test_root_redirects_to_news_list(self):
        response = self.client.get('/')
        self.assertRedirects(response, '/news/')

    def test_news_is_grouped_by_date_newest_first(self):
        response = self.client.get('/news/')
        self.assertEqual(response.status_code, 200)
        content = response.content.decode()
        self.assertLess(content.index('2020-02-22'), content.index('2020-02-10'))
        self.assertLess(content.index('2020-02-10'), content.index('2020-02-09'))
        self.assertContains(response, 'A star is born')

    def test_search_filters_by_title(self):
        response = self.client.get('/news/', {'q': 'star'})
        self.assertContains(response, 'A star is born')
        self.assertNotContains(response, 'News 1')

    def test_search_is_case_insensitive(self):
        response = self.client.get('/news/', {'q': 'STAR'})
        self.assertContains(response, 'A star is born')
        self.assertNotContains(response, 'News 1')

    def test_article_page_and_missing_article(self):
        response = self.client.get('/news/9234732/')
        self.assertContains(response, 'A new star appeared in the sky.')
        self.assertEqual(self.client.get('/news/404/').status_code, 404)

    def test_create_news_appends_article_with_next_link(self):
        response = self.client.post('/news/create/', {'title': 'Fresh news', 'text': 'Body text'})
        self.assertRedirects(response, '/news/')

        with open(self.news_path, encoding='utf-8') as file:
            stored = json.load(file)

        self.assertEqual(len(stored), len(NEWS) + 1)
        self.assertEqual(stored[-1]['title'], 'Fresh news')
        self.assertEqual(stored[-1]['link'], 9234733)
        self.assertContains(self.client.get('/news/'), 'Fresh news')
