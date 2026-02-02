import os
from PIL import Image
from ffcuesplitter.user_service import FileSystemOperations
import music_tag as mt

MAX_DEPTH = 2
OUTPUT_SUBDIR_NAME = "Порезанное"

def attach_artworks(png_path, album_path):
    for root, dirs, files in os.walk(album_path):
        flacs = [f for f in files if f.lower().endswith('.flac')]

        print(f"\n--- Начинаю обработку ---")

        with Image.open(png_path) as img:
            img.thumbnail((1280, 1280), Image.Resampling.LANCZOS)
            img.save(png_path, optimize=True)

        for flac in flacs:
            flac_path = os.path.join(root, flac)
            
            print(f"Файл: {flac}")

            f = mt.load_file(flac_path)
            art = f['artwork']
            with open(png_path, 'rb') as img_in:
                f['artwork'] = img_in.read()
            f.save()
        
        print(f"\n--- Обработка завершена ---")

def split_flac_with_cue(cue_path, flac_path, base_name, root_dir):
    path = root_dir.split(os.path.sep)
    output_dir = os.path.join(".", OUTPUT_SUBDIR_NAME, path[-2], path[-1])

    print(f"\n--- Начинаю обработку альбома: {base_name} ---")

    if not os.path.exists(output_dir):
        print(f"Создаю директорию для нарезанных треков: {output_dir}")
        os.makedirs(output_dir)
    else:
        print(f"Директория для вывода уже существует: {output_dir}")

    try:
        print("Запускаю FFCueSplitter для нарезки...")
        splitter = FileSystemOperations(filename=cue_path, outputdir=output_dir, outputformat='flac')
        splitter.work_on_temporary_directory()
        print(f"✅ Успешно нарезано! Треки сохранены в: {output_dir}")
        return output_dir

    except Exception as e:
        print(f"❌ Ошибка при нарезке файла '{flac_path}':")
        print(e)
        return None


def find_and_process_albums():
    start_path = '.'
    start_path_abs = os.path.abspath(start_path)

    print(f"Сканирую директории, начиная с '{start_path_abs}' до глубины {MAX_DEPTH}...")

    for root, dirs, files in os.walk(start_path):
        # Ограничиваем глубину сканирования
        current_depth = root[len(start_path_abs):].count(os.sep)
        if current_depth >= MAX_DEPTH:
            # Очищаем список dirs, чтобы os.walk не шёл глубже
            dirs[:] = []
            continue

        cue_files = [f for f in files if f.lower().endswith('.cue')]
        if not cue_files:
            continue

        for cue_file in cue_files:
            # Получаем имя файла без расширения (например, 'album')
            base_name, _ = os.path.splitext(cue_file)

            # Ищем соответствующий FLAC файл (независимо от регистра .flac)
            expected_flac = None
            expected_png = None
            for f in files:
                if (os.path.splitext(f)[0] == base_name or os.path.splitext(f)[0] == "cover") and f.lower().endswith('.png'):
                    expected_png = f
                if os.path.splitext(f)[0] == base_name and f.lower().endswith('.flac'):
                    expected_flac = f
                    break

            
            album_dir = None
            if expected_flac:
                cue_full_path = os.path.join(root, cue_file)
                flac_full_path = os.path.join(root, expected_flac)

                print(f"\nНайдена пара для обработки в директории '{root}':")
                print(f"  CUE:  {cue_file}")
                print(f"  FLAC: {expected_flac}")

                album_dir = split_flac_with_cue(cue_full_path, flac_full_path, base_name, root)
            
            if album_dir and expected_png:
                png_full_path = os.path.join(root, expected_png)

                print(f"Найдена обложка для альбома в директории '{root}':")
                print(f"   PNG: {expected_png}")

                attach_artworks(png_full_path, album_dir)


    print("\nСканирование завершено.")


if __name__ == "__main__":
    find_and_process_albums()
    input("Нажмите Enter для выхода...")