"""Find the parts of the site's database that relate to a question.

Everything the chatbot may say comes from `build_passages()`. Only content that
is already public goes in: never drafts, comments or contact messages.

Ranking is BM25 over an index built per question. That takes milliseconds for a
portfolio-sized site and means new content is searchable as soon as it is saved.
"""
import difflib
import math
import re
from collections import Counter
from dataclasses import dataclass

from django.urls import reverse
from django.utils.html import strip_tags

from apps.blog.models import BlogPost
from apps.projects.models import Project
from apps.resume.models import Education, Experience
from portfolio_api.context_processors import get_site_profile

CHUNK_CHARS = 900

STOPWORDS = set(
    'a about an and any are as at be been by can could did do does for from get give had has have he her '
    'here him his how i if in into is it its just let like many me more much my of on or our out '
    'please say says she should show so some tell than that the their them then there these they '
    'this those to up us use used uses using want was we were what whats when where which will with would you your'.split()
)


@dataclass(frozen=True)
class Passage:
    title: str
    url: str
    text: str
    keywords: str = ''  # words visitors use for this that the text itself may lack


@dataclass(frozen=True)
class Match:
    passage: Passage
    score: float
    coverage: float  # share of the question's meaning found in the passage, 0 to 1
    terms: frozenset = frozenset()  # the question's searchable words


def site_owner_name():
    return getattr(get_site_profile(), 'display_name', '') or 'Anoj Rawal'


# ---------- Passages ----------

def _chunks(text):
    """Split long text on paragraph breaks into pieces of about CHUNK_CHARS."""
    chunk = ''
    for paragraph in re.split(r'\n\s*\n', text.replace('\r\n', '\n')):
        paragraph = paragraph.strip()
        if chunk and len(chunk) + len(paragraph) > CHUNK_CHARS:
            yield chunk
            chunk = ''
        chunk = f'{chunk}\n\n{paragraph}'.strip()
    if chunk:
        yield chunk


def _profile_passages(name):
    profile = get_site_profile()
    if not profile:
        return
    facts = []
    if profile.bio:
        facts.append(profile.bio.strip())
    if profile.skill_list:
        facts.append(f"{name}'s skills: {', '.join(profile.skill_list)}.")
    if profile.experience_years:
        years = profile.experience_years
        facts.append(f"{name} has {years} year{'' if years == 1 else 's'} of experience.")
    if profile.location:
        facts.append(f'{name} is based in {profile.location}.')
    for label, url in (
        ('GitHub', profile.github_url), ('LinkedIn', profile.linkedin_url),
        ('X', profile.twitter_url), ('Website', profile.website),
    ):
        if url:
            facts.append(f'{label}: {url}')
    if facts:
        yield Passage(
            f'About {name}', reverse('home'), '\n'.join(facts),
            'who bio background good developer skill technology tech stack tool language know '
            'experience location live based twitter',
        )
    yield Passage(
        'Contact', reverse('contact:form'),
        f'You can reach {name} with the contact form on this site.',
        'contact hire email phone number message reach touch freelance job available talk',
    )


def _resume_passages(name):
    for model, verb, keywords in (
        (Experience, 'worked as', 'experience work job career company employer role position worked'),
        (Education, 'studied', 'education study studied degree college university school course qualification'),
    ):
        entries = list(model.objects.filter(is_published=True))
        url = f"{reverse('experience')}#{model._meta.model_name}"
        if entries:
            title = str(model._meta.verbose_name_plural).capitalize()
            listing = '; '.join(
                f"{e} ({e.start_date:%B %Y} to {f'{e.end_date:%B %Y}' if e.end_date else 'present'})" for e in entries
            )
            yield Passage(title, url, f'{title} of {name}, newest first: {listing}.', f'{keywords} current currently now latest')
        for entry in entries:
            facts = [f'{name} {verb} {entry}.']
            if entry.end_date:
                facts.append(f'This was from {entry.start_date:%B %Y} to {entry.end_date:%B %Y}.')
            else:
                facts.append(f'This started in {entry.start_date:%B %Y} and is ongoing.')
            if entry.location:
                facts.append(f'Location: {entry.location}.')
            if entry.detail:
                facts.append(f"{'Type' if model is Experience else 'Grade'}: {entry.detail}.")
            facts += [point if point.endswith('.') else f'{point}.' for point in entry.points]
            yield Passage(str(entry), url, '\n'.join(facts), keywords if entry.end_date else f'{keywords} current currently now')


def _project_passages(name):
    projects = list(Project.objects.order_by('-created_at'))
    if not projects:
        return
    listing = '; '.join(f'{p.title} ({p.get_status_display().lower()})' for p in projects)
    yield Passage(
        'Projects', reverse('projects:list'),
        f'{name} has {len(projects)} project{"" if len(projects) == 1 else "s"} on this site, newest first: {listing}.',
        'project work portfolio build built made app application recent latest newest all list',
    )
    for project in projects:
        facts = [
            f'{project.title}: {project.short_description.strip()}',
            f'The status of {project.title} is {project.get_status_display().lower()}.',
            f'It started in {project.start_date:%B %Y}.',
        ]
        if project.end_date:
            verb = 'finished' if project.status == 'completed' else 'is planned to finish'
            facts.append(f'It {verb} in {project.end_date:%B %Y}.')
        if project.technology_list:
            facts.append(f"It is built with {', '.join(project.technology_list)}.")
        if project.live_url:
            facts.append(f'Live site: {project.live_url}')
        if project.github_url:
            facts.append(f'Source code: {project.github_url}')
        url = reverse('projects:detail', args=[project.slug])
        yield Passage(project.title, url, '\n'.join(facts), 'project app application technology tech stack tool code date long time take')
        for chunk in _chunks(strip_tags(project.description)):
            yield Passage(project.title, url, chunk, 'project app application')


def _post_passages(name):
    posts = list(BlogPost.objects.filter(status='published'))
    if not posts:
        return
    listing = '; '.join(f'{p.title} ({p.published_at or p.created_at:%B %d, %Y})' for p in posts)
    yield Passage(
        'Blog', reverse('blog:list'),
        f'{name} has published {len(posts)} blog post{"" if len(posts) == 1 else "s"}: {listing}.',
        'blog post article write wrote written writing topic recent latest newest all list',
    )
    for post in posts:
        url = reverse('blog:detail', args=[post.slug])
        if post.excerpt:
            yield Passage(post.title, url, post.excerpt.strip(), f'post article summary {post.tags}')
        for chunk in _chunks(post.content):
            yield Passage(post.title, url, chunk, 'post article')


def build_passages():
    name = site_owner_name()
    return [*_profile_passages(name), *_resume_passages(name), *_project_passages(name), *_post_passages(name)]


# ---------- Search ----------

def _stem(word):
    """Crude stemming, enough to match project/projects or build/building."""
    if len(word) > 4 and word.endswith('ies'):
        word = word[:-3] + 'y'
    elif len(word) > 3 and word.endswith('s') and not word.endswith('ss'):
        word = word[:-1]
    for suffix in ('ing', 'ed'):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[:-len(suffix)]
            break
    return word[:-1] if len(word) > 4 and word.endswith('e') else word


def tokenize(text):
    words = re.findall(r'[\w\u0900-\u097F]+', text.lower())
    return [_stem(word) for word in words if word not in STOPWORDS]


def introduction(passages):
    """For questions like "What do you do?": the profile and the two overviews."""
    overviews = (reverse('home'), reverse('projects:list'), reverse('blog:list'))
    return [Match(p, 1.0, 1.0) for p in passages if p.url in overviews]


def search(question, passages, limit=6):
    """Return the best matching passages, best first. Empty if nothing relates."""
    terms = set(tokenize(question))
    # Everything here is about the owner, so their name says nothing about relevance.
    terms = terms - set(tokenize(site_owner_name())) or terms
    if not terms:
        return []

    indexed = [Counter(tokenize(f'{p.title} {p.title} {p.keywords} {p.text}')) for p in passages]
    vocabulary = Counter(term for counts in indexed for term in counts)
    average_length = sum(c.total() for c in indexed) / max(len(indexed), 1)

    # Forgive typos, in the question or in the content.
    corrected = set()
    for term in terms:
        if term not in vocabulary and len(term) >= 6:
            close = difflib.get_close_matches(term, vocabulary, n=1, cutoff=0.8)
            term = close[0] if close else term
        corrected.add(term)

    def rarity(term):
        found_in = vocabulary[term]
        return math.log(1 + (len(passages) - found_in + 0.5) / (found_in + 0.5))

    weights = {term: rarity(term) for term in corrected}
    matches = []
    for passage, counts in zip(passages, indexed):
        length_penalty = 0.25 + 0.75 * counts.total() / average_length
        score = sum(
            weight * counts[term] * 2.5 / (counts[term] + 1.5 * length_penalty)
            for term, weight in weights.items()
        )
        if score:
            covered = sum(weight for term, weight in weights.items() if counts[term])
            matches.append(Match(passage, score, covered / sum(weights.values()), frozenset(weights)))
    return sorted(matches, key=lambda m: m.score, reverse=True)[:limit]
