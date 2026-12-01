"""books 앱에서 함께 쓰는 외부 API 호출 함수 모음 (OpenAI, 위키피디아).

- 키는 프로젝트 루트(06-pjt)의 .env 에 GMS_KEY 로 둔다. (settings.GMS_KEY)
- 호출은 SSAFY GMS(OpenAI 프록시) 주소로 보낸다. (settings.GMS_BASE_URL)
- 텍스트 생성은 명세에 따라 gpt-5-nano 모델만 사용한다.
"""
import base64
import json
import logging
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from django.conf import settings
from django.core.files.base import ContentFile

logger = logging.getLogger(__name__)

GPT_MODEL = 'gpt-5-nano'
WIKI_API_URL = 'https://ko.wikipedia.org/w/api.php'
WIKI_SUMMARY_URL = 'https://ko.wikipedia.org/api/rest_v1/page/summary/'
# 위키미디어 User-Agent 정책: 프로그램 이름과 연락처(URL 또는 이메일)를 넣어야 덜 막힌다
WIKI_HEADERS = {'User-Agent': 'LittlePrinceShelf/1.0 (https://lab.ssafy.com/pizeon/06-pjt; SSAFY 06-pjt)'}


def get_openai_client():
    """GMS 키와 주소로 OpenAI 클라이언트를 만든다."""
    from openai import OpenAI

    return OpenAI(api_key=settings.GMS_KEY, base_url=settings.GMS_BASE_URL)


def ask_gpt_json(system_prompt, user_prompt):
    """gpt-5-nano 에 질문하고 JSON 응답을 dict 로 돌려준다."""
    client = get_openai_client()
    response = client.chat.completions.create(
        model=GPT_MODEL,
        messages=[
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_prompt},
        ],
        response_format={'type': 'json_object'},
    )
    return json.loads(response.choices[0].message.content)


def _get_json(url, retry=1):
    """위키피디아 API 를 호출한다. 429(요청 과다)면 잠깐 쉬었다가 retry 번 더 시도한다."""
    request = urllib.request.Request(url, headers=WIKI_HEADERS)
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code != 429 or retry <= 0:
            raise
        # Retry-After 를 따르되 사용자가 오래 기다리지 않도록 최대 2초
        wait = min(float(error.headers.get('Retry-After') or 1), 2)
        time.sleep(wait)
        return _get_json(url, retry - 1)


def _wiki_titles(page_title, limit=40):
    """위키피디아 원문(wikitext)에서 《》로 표시된 작품명 후보를 뽑는다.

    API 의 일반 텍스트에는 작품 목록 표가 빠져 있어서 원문에서 직접 찾는다.
    잡지·방송 이름 등도 섞여 있으므로 최종 선택은 GPT 에게 맡긴다.
    """
    params = urllib.parse.urlencode({
        'action': 'parse',
        'page': page_title,
        'prop': 'wikitext',
        'formatversion': 2,
        'format': 'json',
    })
    wikitext = _get_json(f'{WIKI_API_URL}?{params}')['parse']['wikitext']

    titles = []
    for raw in re.findall(r'《([^》]+)》', wikitext):
        # [[문서명|표시명]] → 표시명, [[문서명]] → 문서명
        title = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', raw).strip(' ,')
        if title and title not in titles:
            titles.append(title)
    return titles[:limit]


def search_wikipedia(query):
    """한국어 위키피디아에서 query 를 검색해 요약, 사진, 링크, 작품명 후보를 돌려준다.

    찾지 못하면 빈 dict 를 돌려준다.
    """
    params = urllib.parse.urlencode({
        'action': 'query',
        'list': 'search',
        'srsearch': query,
        'srlimit': 1,
        'format': 'json',
    })
    results = _get_json(f'{WIKI_API_URL}?{params}')['query']['search']
    if not results:
        return {}

    title = results[0]['title']
    summary = _get_json(WIKI_SUMMARY_URL + urllib.parse.quote(title))
    try:
        works = _wiki_titles(title)
    except (urllib.error.URLError, KeyError, ValueError) as error:
        # 위키피디아 쪽 일시 오류는 예상 가능한 실패라 traceback 없이 한 줄만 남김
        logger.warning('위키피디아 작품 목록 조회 실패: %s (%s)', title, error)
        works = []
    return {
        'works': works,
        'title': title,
        'summary': summary.get('extract', ''),
        'image': summary.get('thumbnail', {}).get('source', ''),
        'url': summary.get('content_urls', {}).get('desktop', {}).get('page', ''),
    }


AUTHOR_SYSTEM_PROMPT = (
    '너는 도서 정보를 정리하는 사서다. '
    '주어진 저자 이름, 등록된 도서 정보, 위키피디아 검색 결과를 참고해 저자를 소개한다.\n'
    '규칙:\n'
    '1. author_info: 저자의 국적, 활동 분야, 문학적 특징, 주요 수상 등을 3~4문장으로 소개한다.\n'
    '2. author_works: 저자의 대표작을 3~5개 담은 배열로 준다. 가능하면 3개 이상 채운다.\n'
    '   - 제목은 한국에 출간된 한국어 제목으로 쓴다. 영어 원제나 직역한 제목은 쓰지 않는다.\n'
    '     (예: Norwegian Wood → 상실의 시대, Sapiens → 사피엔스)\n'
    '   - "위키피디아 작품 후보"가 주어지면 반드시 그 목록 안에서만 고른다. '
    '잡지·방송·수상·문학선집 이름은 빼고 저자가 쓴 단행본 위주로 고른다.\n'
    '   - 후보가 없을 때만 네가 확실히 아는 널리 알려진 실제 출간작을 쓴다.\n'
    '   - 등록된 도서가 이 저자의 작품이면 포함한다.\n'
    '   - 존재하지 않는 제목을 지어내지 말고, 확실한 작품이 없을 때만 빈 배열로 둔다.\n'
    '   - 제목에 《》, 따옴표, 출간 연도 같은 부가 정보는 붙이지 않는다.\n'
    '반드시 다음 JSON 형식으로만 답한다: '
    '{"author_info": "...", "author_works": ["작품1", "작품2", "작품3"]}'
)


def _clean_works(works):
    """대표작 목록에서 괄호·따옴표를 지우고 중복을 없애 최대 5개만 남긴다."""
    if not isinstance(works, list):
        works = [works]
    cleaned = []
    for work in works:
        title = str(work).strip().strip('《》〈〉「」『』"\'“”‘’').strip()
        if title and title not in cleaned:
            cleaned.append(title)
    return cleaned[:5]


def generate_author_info(author, book_title='', book_description=''):
    """저자 이름으로 위키피디아를 검색하고 gpt-5-nano 로 작가 정보와 대표작을 만든다.

    반환값: {'author_info': str, 'author_works': list[str], 'author_image': str}
    """
    try:
        wiki = search_wikipedia(f'{author} 작가')
    except (urllib.error.URLError, KeyError, ValueError) as error:
        logger.warning('위키피디아 검색 실패: %s (%s)', author, error)
        wiki = {}

    # 엉뚱한 문서가 검색되면(예: 없는 작가) 위키 정보를 쓰지 않는다
    if author.replace(' ', '') not in wiki.get('title', '').replace(' ', ''):
        wiki = {}

    user_prompt = (
        f'저자 이름: {author}\n'
        f'등록된 도서 제목: {book_title}\n'
        f'등록된 도서 설명: {book_description}\n'
        f'위키피디아 검색 결과: {wiki.get("summary") or "없음"}\n'
        f'위키피디아 작품 후보: {", ".join(wiki.get("works", [])) or "없음"}'
    )
    data = ask_gpt_json(AUTHOR_SYSTEM_PROMPT, user_prompt)

    return {
        'author_info': str(data.get('author_info', '')).strip(),
        'author_works': _clean_works(data.get('author_works') or []),
        'author_image': wiki.get('image', ''),
    }


def fill_author_info(book):
    """book 의 저자 정보 필드를 AI 결과로 채운다. 저장은 호출한 쪽에서 한다.

    API 키가 없거나 호출이 실패해도 도서 저장은 막지 않도록 False 만 돌려준다.
    """
    try:
        result = generate_author_info(book.author, book.title, book.description)
    except Exception:
        logger.exception('작가 정보 생성 실패: %s', book.author)
        return False

    book.author_info = result['author_info']
    book.author_works = result['author_works']
    book.author_image = result['author_image']
    return True


KEYWORD_SYSTEM_PROMPT = (
    '너는 독서 감상문의 감정과 분위기를 분석한다. '
    '책 표지 이미지에 쓸 키워드 5개를 뽑아 '
    '반드시 {"keywords": ["...", "...", "...", "...", "..."]} 형태의 JSON으로만 답한다.'
)


def extract_keywords(thread):
    """도서 제목, 저자, 쓰레드 본문 감정으로 키워드 5개를 추출한다."""
    user_prompt = (
        f'도서 제목: {thread.book.title}\n'
        f'저자: {thread.book.author}\n'
        f'감상문 제목: {thread.title}\n'
        f'감상문 본문: {thread.content}'
    )
    return ask_gpt_json(KEYWORD_SYSTEM_PROMPT, user_prompt)['keywords'][:5]


IMAGE_MODEL = 'gemini-3.1-flash-lite-image'  # GMS 이미지 모델 중 가장 저렴 (dall-e-3 미지원)


def generate_image(prompt):
    """GMS Gemini 주소로 이미지를 만들어 (바이트, 확장자) 를 돌려준다."""
    body = {
        'contents': [{'parts': [{'text': prompt}]}],
        'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': '1:1'}},
    }
    request = urllib.request.Request(
        f'{settings.GMS_GEMINI_URL}/models/{IMAGE_MODEL}:generateContent',
        data=json.dumps(body).encode(),
        headers={'Content-Type': 'application/json', 'x-goog-api-key': settings.GMS_KEY},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        data = json.load(response)
    for part in data['candidates'][0]['content']['parts']:
        if 'inlineData' in part:
            ext = part['inlineData'].get('mimeType', 'image/png').split('/')[-1]
            return base64.b64decode(part['inlineData']['data']), ext
    raise ValueError('이미지 응답이 없습니다')


def generate_cover(thread):
    """키워드로 프롬프트를 만들고 gemini 로 커버를 그려 thread.cover_image 에 저장한다."""
    keywords = extract_keywords(thread)
    prompt = (
        f'A whimsical watercolor storybook illustration in the spirit of The Little Prince, '
        f'with a tiny planet, stars and a soft night sky or desert, expressing these moods: {", ".join(keywords)}. '
        f'Inspired by the book "{thread.book.title}". '
        'Full-bleed artwork filling the whole square canvas. '
        'Not a book mockup, no frame, no border, no background wall, no text, no letters.'
    )
    data, ext = generate_image(prompt)
    thread.mood_keywords = keywords
    thread.cover_image.save(f'thread_{thread.pk}.{ext}', ContentFile(data))
