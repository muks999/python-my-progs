import requests
import re

def extract_playlist_id(playlist_url):
    """
    Извлекает ID плейлиста из различных форматов ссылок YouTube
    """
    # Различные паттерны для извлечения ID плейлиста
    patterns = [
        r'list=([a-zA-Z0-9_-]+)',  # Стандартный формат
        r'youtube\.com/playlist\?list=([a-zA-Z0-9_-]+)',  # Прямая ссылка на плейлист
        r'youtube\.com/watch\?.*list=([a-zA-Z0-9_-]+)',  # Ссылка на видео в плейлисте
    ]
    
    for pattern in patterns:
        match = re.search(pattern, playlist_url)
        if match:
            playlist_id = match.group(1)
            print(f"Найден ID плейлиста: {playlist_id}")
            return playlist_id
    
    return None

def get_playlist_videos(api_key, playlist_id):
    """
    Получает список видео из плейлиста YouTube
    """
    base_url = "https://www.googleapis.com/youtube/v3/playlistItems"
    videos = []
    page_token = None
    
    print("Начинаем загрузку данных из плейлиста...")
    
    try:
        while True:
            # Параметры запроса к API
            params = {
                'part': 'snippet',
                'playlistId': playlist_id,
                'maxResults': 50, # Максимум 50 видео за один запрос
                'key': api_key
            }
            
            if page_token:
                params['pageToken'] = page_token

            # Выполняем запрос к YouTube API    
            response = requests.get(base_url, params=params)
            response.raise_for_status() # Проверяем на ошибки HTTP
            data = response.json()
            
            # Обрабатываем полученные данные
            if 'error' in data:
                error_message = data['error'].get('message', 'Неизвестная ошибка')
                print(f"Ошибка API: {error_message}")
                return []
            
            if 'items' not in data:
                print("В ответе API нет 'items'")
                break
                
            for item in data['items']:
                if 'snippet' not in item:
                    continue
                    
                snippet = item['snippet']
                if 'resourceId' not in snippet or 'videoId' not in snippet['resourceId']:
                    continue

                # Извлекаем ID видео    
                video_id = snippet['resourceId']['videoId']
                video_title = snippet.get('title', 'Без названия')
                # Формируем полную ссылку
                video_url = f"https://www.youtube.com/watch?v={video_id}&list={playlist_id}"
                
                video_info = {
                    'url': video_url,
                    'title': video_title,
                    'id': video_id
                }
                videos.append(video_info)
                print(f"Найдено видео: {video_title}")
            
            # Проверяем, есть ли следующая страница
            page_token = data.get('nextPageToken')
            if not page_token:
                break
                
        print(f"\nУспешно загружено {len(videos)} видео!")
        return videos
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
        return []
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return []

def save_links_to_file(videos, filename="playlist_links.txt"):
    """
    Сохраняет ссылки в файл
    """
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("Ссылки на видео из плейлиста:\n")
            f.write("=" * 50 + "\n")
            for i, video in enumerate(videos, 1):
                f.write(f"{i:2d}. {video['title']}\n")
                f.write(f"    {video['url']}\n\n")
        print(f"Ссылки сохранены в файл: {filename}")
    except Exception as e:
        print(f"Ошибка при сохранении в файл: {e}")

def main():
    API_KEY = 'AIzaSyA7if6Mqy33FC2i-sN7f_u2yaxaeLzcXzI'
    
    if API_KEY == 'ВАШ_API_КЛЮЧ_ЗДЕСЬ':
        print("ОШИБКА: Вы не указали API ключ!")
        print("Замените 'ВАШ_API_КЛЮЧ_ЗДЕСЬ' на ваш реальный API ключ")
        return
    
    # Запрос ссылки у пользователя
    print("=" * 60)
    print("YouTube Playlist Link Extractor")
    print("=" * 60)
    
    playlist_url = input("Введите ссылку на плейлист YouTube: ").strip()
    
    # Извлекаем ID плейлиста
    playlist_id = extract_playlist_id(playlist_url)
    
    if not playlist_id:
        print("ОШИБКА: Не удалось извлечь ID плейлиста из указанной ссылки!")
        return
    
    # Получаем список видео
    video_links = get_playlist_videos(API_KEY, playlist_id)
    
    # Проверяем, что video_links - это список и он не пуст
    if not video_links:
        print("Не удалось получить видео из плейлиста")
        return
        
    # Проверяем тип первого элемента
    if isinstance(video_links[0], str):
        print("Ошибка: получен список строк, а ожидался список словарей")
        return

    # Выводим результат    
    print("\n" + "=" * 60)
    print("СПИСОК ВИДЕО ИЗ ПЛЕЙЛИСТА:")
    print("=" * 60)
    
    for i, video in enumerate(video_links, 1):
        # Проверяем, что video - это словарь
        if isinstance(video, dict):
            print(f"{i:2d}. {video['title']}")
            print(f"    {video['url']}")
        else:
            print(f"{i:2d}. Неверный формат данных: {video}")
    
    # Предлагаем сохранить в файл
    save = input("\nСохранить ссылки в файл? (y/n): ").lower()
    if save == 'y':
        save_links_to_file(video_links)

# Запускаем программу
if __name__ == "__main__":
    main()