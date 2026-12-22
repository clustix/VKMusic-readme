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
