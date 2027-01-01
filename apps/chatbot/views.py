from django.conf import settings
from django.http import JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from apps.security.limits import DAY, MINUTE, allow

from .answers import answer_question

MAX_QUESTION_LENGTH = 300
MAX_SAVED_MESSAGES = 10
SESSION_KEY = 'chat'


@never_cache
@require_http_methods(['GET', 'POST'])
def chat(request):
    """GET returns this visitor's conversation, POST asks a question."""
    history = request.session.get(SESSION_KEY, [])
    if request.method == 'GET':
        return JsonResponse({'messages': history})

    question = ' '.join(request.POST.get('question', '').split())
    if not question:
        return JsonResponse({'error': 'Type a question first.'}, status=400)
    if len(question) > MAX_QUESTION_LENGTH:
        return JsonResponse(
            {'error': f'Please keep your question under {MAX_QUESTION_LENGTH} characters.'}, status=400,
        )

    if not allow(request, 'chat', 30, 10 * MINUTE):
        return JsonResponse({'error': 'That was a lot of questions. Please try again in a few minutes.'}, status=429)

    # Past these limits the chatbot still answers, by quoting passages without AI.
    answer = answer_question(question, history, may_use_ai=lambda: allow(
        request, 'chat-ai', settings.CHATBOT_VISITOR_LIMIT, DAY, site_limit=settings.CHATBOT_DAILY_LIMIT,
    ))
    message = {'question': question, 'answer': answer.text, 'sources': answer.sources}
    request.session[SESSION_KEY] = [*history, message][-MAX_SAVED_MESSAGES:]
    return JsonResponse(message)


@require_POST
def clear(request):
    request.session.pop(SESSION_KEY, None)
    return JsonResponse({'messages': []})
