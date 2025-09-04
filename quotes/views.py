from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.paginator import Paginator
import random

from .models import Quote
from .forms import QuoteForm


def index(request):
    """
    Главная: выбирает одну случайную цитату с учётом веса и увеличивает счётчик просмотров.
    """
    quotes = list(Quote.objects.all())
    if not quotes:
        return render(request, 'quotes/index.html', {'quote': None})

    # Безопасный взвешенный выбор: если веса валидны, используем random.choices
    weights = [q.weight for q in quotes]
    try:
        selected = random.choices(quotes, weights=weights, k=1)[0]
    except Exception:
        # запасной вариант — случайный выбор без веса
        selected = random.choice(quotes)

    # Увеличиваем просмотры и сохраняем
    selected.views = selected.views + 1
    selected.save(update_fields=['views'])

    voted = request.session.get(f'voted_{selected.id}')
    return render(request, 'quotes/index.html', {'quote': selected, 'voted': voted})


def top_quotes(request):
    """
    Топ-10 цитат по лайкам.
    """
    top = Quote.objects.order_by('-likes')[:10]
    return render(request, 'quotes/top.html', {'quotes': top})


def add_quote(request):
    """
    Страница добавления цитаты через форму (дополнительно к admin).
    """
    if request.method == 'POST':
        form = QuoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('quotes:index')
    else:
        form = QuoteForm()
    return render(request, 'quotes/add.html', {'form': form})


@require_POST
def vote(request, pk):
    """
    Голосование (лайк/дизлайк) — POST-запрос.
    Блокировка повторного голоса через session: request.session['voted_{id}']=...
    """
    q = get_object_or_404(Quote, pk=pk)
    action = request.POST.get('action')
    if action not in ('like', 'dislike'):
        return HttpResponseBadRequest("Invalid action")

    session_key = f'voted_{q.id}'
    if request.session.get(session_key):
        return JsonResponse({'status': 'already_voted', 'likes': q.likes, 'dislikes': q.dislikes})

    if action == 'like':
        q.likes = q.likes + 1
        request.session[session_key] = 'like'
    else:
        q.dislikes = q.dislikes + 1
        request.session[session_key] = 'dislike'

    q.save(update_fields=['likes', 'dislikes'])
    # Django автоматически сохранит сессию при изменении request.session
    return JsonResponse({'status': 'ok', 'likes': q.likes, 'dislikes': q.dislikes})


def dashboard(request):
    """
    Дашборд: фильтр по min_views и сортировка по likes или views.
    """
    try:
        min_views = int(request.GET.get('min_views', 0))
    except (ValueError, TypeError):
        min_views = 0

    order = request.GET.get('order', 'likes')  # 'likes' или 'views'

    qs = Quote.objects.filter(views__gte=min_views)
    if order == 'views':
        qs = qs.order_by('-views', '-likes', '-created_at')
    else:
        qs = qs.order_by('-likes', '-views', '-created_at')

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'quotes/dashboard.html', {
        'page_obj': page_obj,
        'min_views': min_views,
        'order': order,
    })
