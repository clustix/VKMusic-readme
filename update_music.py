import os
import re
import json
from pathlib import Path
from xml.etree import ElementTree
import requests


def lookup(artist, title):
    path = Path('audius-card.json')
    result = {'artist': artist, 'title': title, 'match': None}
    if artist and title:
        if path.exists():
            old = json.loads(path.read_text(encoding='utf8'))
            if (old.get('artist'), old.get('title')) == (artist, title):
                print('Audius: cached metadata')
                return
        key = os.getenv('AUDIUS_API_KEY')
        if not key:
            print('::warning::Missing AUDIUS_API_KEY')
            return
        response = requests.get('https://api.audius.co/v1/tracks/search',
                                params={'query': artist + ' ' + title, 'limit': 20},
                                headers={'x-api-key': key}, timeout=12)
        response.raise_for_status()

        def norm(s):
            return ' '.join(re.findall(r'[^\W_]+', (s or '').casefold()))

        names = {norm(artist), re.split(r'\s+(?:feat|ft|featuring)\s+', norm(artist))[0]}
        matches = {}
        for entry in response.json()['data']:
            user = entry.get('user') or {}
            if not names.intersection({norm(user.get('name')), norm(user.get('handle'))}):
                continue
            if norm(entry.get('title')) in (norm(title), norm(artist+' '+title)) and entry.get('id'):
                matches[entry['id']] = dict(id=entry['id'], artist=user.get('name'), title=entry['title'])
        if len(matches) == 1:
            result['match'] = next(iter(matches.values()))
        print('Audius: matching records:', len(matches))
        # Сайт сверяет подписи с отображаемым текстом SVG.
        labels = {e.get('y'): ''.join(e.itertext()).strip()
                  for e in ElementTree.parse('music-card-dark.svg').iter()
                  if e.get('x') == '160' and e.tag.split('}')[-1] == 'text'}
        result.update(artist=labels['182'], title=labels['155'])
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


from vk import get_vk_music
from lastfm import get_cover_url
from card import generate_svg
from profile_card import generate_profile_cards
from readme import update_readme
from cache import get_last_track, save_last_track

if __name__ == '__main__':
    artist, title = get_vk_music()
    is_now_playing = bool(artist and title)
    cached_cover = None
    if not is_now_playing:
        artist, title, cached_cover = get_last_track()

    cover_url = None
    if artist and title:
        cover_url = get_cover_url(artist, title) or cached_cover

    if is_now_playing:
        save_last_track(artist, title, cover_url)

    # Keep the original README card and all existing behavior.
    svg = generate_svg(artist, title, cover_url, is_now_playing=is_now_playing)
    with open('music-card.svg', 'w', encoding='utf-8') as f:
        f.write(svg)
    update_readme('./music-card.svg')

    # New matching dark/light cards for the clustix profile.
    generate_profile_cards(artist, title, cover_url, is_now_playing=is_now_playing)

    # Ошибка внешнего каталога не должна останавливать обновление карточки ВК.
    try:
        lookup(artist, title)
    except Exception as exc:
        status = getattr(getattr(exc, 'response', None), 'status_code', '')
        print('::warning::Audius lookup failed:', type(exc).__name__, status)
