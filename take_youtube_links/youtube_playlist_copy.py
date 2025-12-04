import requests
import re
import datetime
import csv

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
            # Проверяем наличие ошибки в ответе API
            if 'error' in data:
                error_msg = data['error']['message'] if 'message' in data['error'] else 'Неизвестная ошибка API'
                print(f"Ошибка API: {error_msg}")
                return []
            
            if 'items' in data:
                for item in data['items']:
                    # Проверяем наличие всех необходимых полей
                    if ('snippet' in item and 
                        'resourceId' in item['snippet'] and 
                        'videoId' in item['snippet']['resourceId']):
                        
                        video_id = item['snippet']['resourceId']['videoId']
                        video_title = item['snippet'].get('title', 'Без названия')
                        video_url = f"https://www.youtube.com/watch?v={video_id}&list={playlist_id}"
                        
                        videos.append({
                            'url': video_url,
                            'title': video_title,
                            'id': video_id
                        })
                        print(f"Найдено видео: {video_title}")
                    else:
                        print("Пропущен элемент с неполными данными")
            
            # Проверяем, есть ли следующая страница
            page_token = data.get('nextPageToken')
            if not page_token:
                break
                
        print(f"\nУспешно загружено {len(videos)} видео!")
        return videos
        
    except requests.exceptions.RequestException as e:
        print(f"Ошибка при запросе к API: {e}")
        return []
    except KeyError as e:
        print(f"Ошибка в структуре данных: {e}")
        return []
    except Exception as e:
        print(f"Неожиданная ошибка: {e}")
        return []

def save_links_to_file(videos, playlist_url, filename, append=False):
    """
    Сохраняет список ссылок в файл; если append=True — дозаписывает, иначе перезаписывает.
    """
    try:
        mode = 'a' if append else 'w'  # Режим дозаписи или перезаписи
        with open(filename, mode, newline='', encoding='utf-8') as f:
            # Если дозаписываем, добавляем разделитель
            if append:
                f.write("\n\n" + "=" * 80 + "\n")
                f.write(f"ДОБАВЛЕНО: {datetime.date.today().strftime('%Y-%m-%d')}\n")    
                f.write(f"ПЛЕЙЛИСТ: {playlist_url}\n")
                f.write("=" * 80 + "\n\n")
            
            # Первая часть: подробный список с номерами и названиями
            f.write("Ссылки на видео из плейлиста:\n")
            f.write("-" * 50 + "\n")
            for i, video in enumerate(videos, 1):
                if isinstance(video, dict):
                    f.write(f"{i:2d}. {video.get('title', 'Без названия')}\n")
                    f.write(f"    {video.get('url', 'Ссылка недоступна')}\n\n")
                else:
                    f.write(f"{i:2d}. {str(video)}\n\n")
            
            f.write("\n" + "-" * 50 + "\n")
            f.write("ПРОСТОЙ СПИСОК ССЫЛОК (для копирования):\n")
            f.write("-" * 50 + "\n")
            writer = csv.writer(f)
            if not append:
                writer.writerow(['URL', 'Название', 'ID видео'])
            # Вторая часть: простой список ссылок (по одной на строку)
            for video in videos:
                if isinstance(video, dict):
                    f.write(f"{video.get('url', 'Ссылка недоступна')}\n")
                else:
                    f.write(f"{str(video)}\n")
                writer.writerow([video['url'], video['title'], video['id']])    
        action = "дописаны" if append else "сохранены"
        print(f"Ссылки {action} в файл: {filename}")
    except Exception as e:
        print(f"Ошибка при сохранении в файл: {e}")

def check_file_exists(filename):
    """
    Проверяет, существует ли файл
    """
    try:
        with open(filename, 'r'):
            return True
    except FileNotFoundError:
        return False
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
    if video_links:
        print("\n" + "=" * 60)
        print("СПИСОК ВИДЕО ИЗ ПЛЕЙЛИСТА:")
        print("=" * 60)
        
        for i, video in enumerate(video_links, 1):
            if isinstance(video, dict):
                print(f"{i:2d}. {video.get('title', 'Без названия')}")
                print(f"    {video.get('url', 'Ссылка недоступна')}")
        
        # Проверяем, существует ли файл
        filename = "playlist_links.txt"
        file_exists = check_file_exists(filename)
        
        # Предлагаем сохранить в файл
        if file_exists:
            save_option = input("\nФайл уже существует. Добавить в конец файла? (y/n): ").lower()
            if save_option == 'y':
                save_links_to_file(video_links, playlist_url, filename, append=True)
            else:
                overwrite = input("Перезаписать файл? (y/n): ").lower()
                if overwrite == 'y':
                    save_links_to_file(video_links, playlist_url, filename, append=False)
        else:
            save_option = input("\nСохранить ссылки в файл? (y/n): ").lower()
            if save_option == 'y':
                save_links_to_file(video_links, playlist_url, filename, append=False)
    
    else:
        print("Не удалось получить видео из плейлиста")
# Запускаем программу
if __name__ == "__main__":
    main()
#test git    