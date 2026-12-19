import json
from datetime import datetime
from itertools import groupby

from django.conf import settings
from django.http import Http404
from django.shortcuts import redirect, render


def _load_news():
    """Read the news list from the JSON storage."""
    try:
        with open(settings.NEWS_JSON_PATH, 'r', encoding='utf-8') as news_file:
            return json.load(news_file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def news_list(request):
    """Main page with the news grouped by date, most recent first."""
    query = request.GET.get('q', '')
    news = _load_news()
    if query:
        query_lower = query.lower()
        news = [item for item in news if query_lower in item.get('title', '').lower()]
    # Within a date the titles are sorted alphabetically, dates are newest first.
    news.sort(key=lambda item: item.get('title', ''))
    news.sort(key=lambda item: item.get('created', ''), reverse=True)
    groups = []
    for date, items in groupby(news, key=lambda item: item['created'][:10]):
        groups.append({'date': date, 'articles': list(items)})
    return render(request, 'main.html', {'groups': groups, 'query': query})


def coming_soon(request):
    """The site is complete, so the landing page redirects to the news list."""
    return redirect('news_list')


def article(request, post_id):
    """Separate page for a single news article."""
    for item in _load_news():
        if int(item.get('link', 0)) == post_id:
            return render(request, 'article.html', {'article': item})
    raise Http404('News not found')


def create_news(request):
    """Show the form for a new article and store the submitted one."""
    if request.method == 'POST':
        news = _load_news()
        existing_links = [int(item.get('link', 0)) for item in news]
        new_link = max(existing_links, default=0) + 1
        news.append({
            'created': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'text': request.POST.get('text', '').strip(),
            'title': request.POST.get('title', '').strip(),
            'link': new_link,
        })
        with open(settings.NEWS_JSON_PATH, 'w', encoding='utf-8') as news_file:
            json.dump(news, news_file, ensure_ascii=False, indent=2)
        return redirect('news_list')
    return render(request, 'create.html')
