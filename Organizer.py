import os
import shutil
import re
import sys
import io
from datetime import datetime

# Установка кодировки UTF-8 для вывода
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# Автоматическое определение путей
if getattr(sys, 'frozen', False):
    # Если запущен как .exe
    source_folder = os.path.dirname(sys.executable)
    base_dest_folder = os.path.dirname(source_folder)
else:
    # Если запущен как скрипт
    source_folder = "C:/Users/user/Desktop/Manuals/Sorting"
    base_dest_folder = "C:/Users/user/Desktop/Manuals"

# Создаем папку для логов
logs_folder = os.path.join(base_dest_folder, "Logs")
os.makedirs(logs_folder, exist_ok=True)

# Список файлов, которые нужно исключить из сортировки
excluded_files = ["Структура.txt", "ManualSorter.exe"]

# Функция для генерации уникального имени файла
def get_unique_filename(folder_path, filename):
    base_name, extension = os.path.splitext(filename)
    counter = 1
    new_filename = filename
    
    while os.path.exists(os.path.join(folder_path, new_filename)):
        new_filename = f"{base_name}_{counter}{extension}"
        counter += 1
    
    return new_filename

# Функция для извлечения первых букв из имени файла
def extract_first_letters(filename):
    # Удаляем расширение файла
    name_without_ext = os.path.splitext(filename)[0]
    
    # Извлекаем первые буквенные символы (латинские, 1-2 символа, нижний регистр)
    match = re.match(r'^([a-z]{1,2})', name_without_ext.lower())
    if match:
        return match.group(1)  # Возвращаем в нижнем регистре
    return None

# Функция для извлечения производителя, префикса третьего уровня, версии/даты и имени файла
def extract_parts(filename, prefix1):
    # Удаляем расширение файла
    name_without_ext = os.path.splitext(filename)[0]
    
    # Удаляем префикс первого уровня из начала имени
    pattern = re.compile(re.escape(prefix1), re.IGNORECASE)
    remaining_name = pattern.sub('', name_without_ext, 1).strip()
    
    # Убираем лишние символы в начале
    remaining_name = re.sub(r'^[_\s\-]+', '', remaining_name)
    
    # Разделяем оставшуюся часть на компоненты
    parts = remaining_name.split('_')
    
    manufacturer = None
    prefix3 = None
    version_or_date = None
    product_name = None
    
    # Первый компонент - производитель
    if parts:
        manufacturer = parts[0]
        
        # Остальные компоненты
        remaining_parts = parts[1:]
        
        # Ищем префикс третьего уровня (1-2 латинские буквы в нижнем регистре)
        for i, part in enumerate(remaining_parts):
            if re.match(r'^([a-z]{1,2})$', part.lower()):
                prefix3 = part.lower()
                # Удаляем найденный префикс из списка
                remaining_parts.pop(i)
                break
        
        # Ищем версию/дату
        for i, part in enumerate(remaining_parts):
            if is_version_or_date(part):
                version_or_date = part
                # Удаляем найденную версию/дату из списка
                remaining_parts.pop(i)
                break
        
        # Оставшиеся части - это название продукта
        product_name = '_'.join(remaining_parts) if remaining_parts else "Документ"
    
    # Очищаем названия от лишних символов
    if manufacturer:
        manufacturer = re.sub(r'^[_\s\-]+', '', manufacturer)
        manufacturer = re.sub(r'[_\s\-]+$', '', manufacturer)
    
    if product_name:
        product_name = re.sub(r'^[_\s\-]+', '', product_name)
        product_name = re.sub(r'[_\s\-]+$', '', product_name)
    
    return manufacturer, prefix3, version_or_date, product_name

# Функция для проверки, является ли строка версией или датой
def is_version_or_date(s):
    # Проверяем, является ли строка версией (начинается с v и содержит цифры и точки)
    if re.match(r'^v\d', s.lower()):
        return True
    # Проверяем, является ли строка датой в формате ГГГГ.ММ
    if re.match(r'^\d{4}\.\d{2}$', s):
        return True
    return False

# Функция для поиска или создания соответствующей папки первого уровня
def find_or_create_first_level_folder(prefix):
    # Проверяем существующие папки в базовой директории
    for folder_name in os.listdir(base_dest_folder):
        folder_path = os.path.join(base_dest_folder, folder_name)
        if os.path.isdir(folder_path):
            # Проверяем, начинается ли имя папки с нужного префикса (без учета регистра)
            if folder_name.lower().startswith(prefix.lower() + '_'):
                return folder_path
    
    # Если папка не найдена, создаем новую
    new_folder_name = f"{prefix}_НоваяПапка"
    new_folder_path = os.path.join(base_dest_folder, new_folder_name)
    os.makedirs(new_folder_path, exist_ok=True)
    print(f"Создана новая папка первого уровня: {new_folder_name}")
    return new_folder_path

# Функция для поиска или создания папки производителя
def find_or_create_manufacturer_folder(first_level_folder, manufacturer):
    if not manufacturer:
        return first_level_folder
    
    # Проверяем существующие папки в папке первого уровня
    for folder_name in os.listdir(first_level_folder):
        folder_path = os.path.join(first_level_folder, folder_name)
        if os.path.isdir(folder_path) and folder_name.lower() == manufacturer.lower():
            return folder_path
    
    # Если папка не найдена, создаем новую
    new_folder_path = os.path.join(first_level_folder, manufacturer)
    os.makedirs(new_folder_path, exist_ok=True)
    print(f"Создана новая папка производителя: {manufacturer}")
    return new_folder_path

# Функция для поиска или создании папки третьего уровня
def find_or_create_third_level_folder(manufacturer_folder, prefix3):
    if not prefix3:
        return manufacturer_folder
    
    # Проверяем существующие папки в папке производителя
    for folder_name in os.listdir(manufacturer_folder):
        folder_path = os.path.join(manufacturer_folder, folder_name)
        if os.path.isdir(folder_path):
            # Проверяем, начинается ли имя папки с нужного префикса (без учета регистра)
            if folder_name.lower().startswith(prefix3.lower() + '_'):
                return folder_path
    
    # Если папка не найдена, создаем новую
    new_folder_name = f"{prefix3}_НоваяПапка"
    new_folder_path = os.path.join(manufacturer_folder, new_folder_name)
    os.makedirs(new_folder_path, exist_ok=True)
    print(f"Создана новая папка третьего уровня: {new_folder_name}")
    return new_folder_path

# Функция для поиска или создания папки продукта (четвертый уровень)
def find_or_create_product_folder(third_level_folder, product_name):
    if not product_name or product_name == "Документ":
        return third_level_folder
    
    # Проверяем существующие папки в папке третьего уровня
    for folder_name in os.listdir(third_level_folder):
        folder_path = os.path.join(third_level_folder, folder_name)
        if os.path.isdir(folder_path) and folder_name.lower() == product_name.lower():
            return folder_path
    
    # Если папка не найдена, создаем новую
    new_folder_path = os.path.join(third_level_folder, product_name)
    os.makedirs(new_folder_path, exist_ok=True)
    print(f"Создана новая папка продукта: {product_name}")
    return new_folder_path

# Функция для поиска или создания папки версии/даты (пятый уровень)
def find_or_create_version_folder(product_folder, version_or_date):
    if not version_or_date:
        return product_folder
    
    # Проверяем существующие папки в папке продукта
    for folder_name in os.listdir(product_folder):
        folder_path = os.path.join(product_folder, folder_name)
        if os.path.isdir(folder_path) and folder_name.lower() == version_or_date.lower():
            return folder_path
    
    # Если папка не найдена, создаем новую
    new_folder_path = os.path.join(product_folder, version_or_date)
    os.makedirs(new_folder_path, exist_ok=True)
    print(f"Создана новая папка версии/даты: {version_or_date}")
    return new_folder_path

# Создаем базовую папку, если её нет
os.makedirs(base_dest_folder, exist_ok=True)

# Получаем список всех папки в базовой директории для отладки
existing_folders = [f for f in os.listdir(base_dest_folder) if os.path.isdir(os.path.join(base_dest_folder, f))]
print(f"Существующие папки: {existing_folders}")

# Создаем лог-файл в папке Logs
log_file = os.path.join(logs_folder, f"sorting_errors_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")

# Записываем заголовок в лог-файл
with open(log_file, 'w', encoding='utf-8') as log:
    log.write(f"--- Лог сортировки мануалов ---\n")
    log.write(f"Дата и время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    log.write(f"Исходная папка: {source_folder}\n")
    log.write(f"Базовая папка назначения: {base_dest_folder}\n")
    log.write(f"Исключенные файлы: {', '.join(excluded_files)}\n")
    log.write("-" * 50 + "\n\n")

# Обрабатываем все файлы в исходной папке
for filename in os.listdir(source_folder):
    file_path = os.path.join(source_folder, filename)
    
    # Пропускаем подпапки, лог-файлы и исключенные файлы
    if (os.path.isfile(file_path) and 
        not filename.endswith('.log') and 
        filename not in excluded_files):
        
        print(f"\nОбрабатываем файл: {filename}")
        
        try:
            # Извлекаем первые буквы из имени файла
            prefix1 = extract_first_letters(filename)
            
            if prefix1:
                print(f"Извлеченный префикс 1 уровня: {prefix1}")
                
                # Извлекаем производителя, префикс 3 уровня, версию/дату и название продукта
                manufacturer, prefix3, version_or_date, product_name = extract_parts(filename, prefix1)
                print(f"Производитель: {manufacturer}")
                print(f"Префикс 3 уровня: {prefix3}")
                print(f"Версия/Дата: {version_or_date}")
                print(f"Название продукта: {product_name}")
                
                # Добавляем расширение к новому имени файла
                file_extension = os.path.splitext(filename)[1]
                new_filename_with_extension = product_name + file_extension
                
                # Ищем или создаем папку первого уровня
                first_level_folder = find_or_create_first_level_folder(prefix1)
                
                # Ищем или создаем папку производителя
                manufacturer_folder = find_or_create_manufacturer_folder(first_level_folder, manufacturer)
                
                # Ищем или создаем папку третьего уровня
                third_level_folder = find_or_create_third_level_folder(manufacturer_folder, prefix3)
                
                # Ищем или создаем папку продукта (четвертый уровень)
                product_folder = find_or_create_product_folder(third_level_folder, product_name)
                
                # Ищем или создаем папку версии/даты (пятый уровень)
                version_folder = find_or_create_version_folder(product_folder, version_or_date)
                
                # Генерируем уникальное имя файла
                final_filename = get_unique_filename(version_folder, new_filename_with_extension)
                
                # Перемещаем файл с новым именем
                shutil.move(file_path, os.path.join(version_folder, final_filename))
                print(f'Файл "{filename}" перемещен в папку "{os.path.basename(version_folder)}" как "{final_filename}"')
                
                # Записываем успешное действие в лог
                with open(log_file, 'a', encoding='utf-8') as log:
                    log.write(f"УСПЕХ: {filename} -> {os.path.join(version_folder, final_filename)}\n")
                    
            else:
                error_msg = f'Файл "{filename}" не начинается с латинских букв. Оставляем в исходной папке.'
                print(error_msg)
                with open(log_file, 'a', encoding='utf-8') as log:
                    log.write(f"ПРОПУСК: {error_msg}\n")
                
        except Exception as e:
            # Записываем ошибку в лог и оставляем файл в исходной папке
            error_msg = f'Ошибка при обработке файла "{filename}": {str(e)}'
            print(error_msg)
            with open(log_file, 'a', encoding='utf-8') as log:
                log.write(f"ОШИБКА: {error_msg}\n")
    elif filename in excluded_files:
        # Записываем в лог информацию об исключенном файле
        info_msg = f'Файл "{filename}" исключен из обработки (в списке исключений).'
        print(info_msg)
        with open(log_file, 'a', encoding='utf-8') as log:
            log.write(f"ИСКЛЮЧЕН: {info_msg}\n")

print(f"\nОбработка завершена. Лог сохранен в файле: {log_file}")