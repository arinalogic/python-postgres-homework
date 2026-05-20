# main.py
import time
from postgres_driver import PostgresDriver

def print_report(totals_data):
    """Пункт 4: Вывод результата в консоль в читабельном виде."""
    print("-" * 35)
    for row in totals_data:
        # Формат вывода: Имя — 1250.00
        print(f"{row['name']} — {row['total_amount']}")
    print("-" * 35)

def main():
    print("=== [START] Запуск демонстрации лабораторной работы ===")
    
    # Создаем экземпляр класса-драйвера (Пункт 6)
    driver = PostgresDriver()
    
    # 1. Создание таблиц
    print("\n[Шаг 1] Создание таблиц в pgAdmin (public)...")
    driver.create_tables()
    
    # 2. Добавление пользователей и заказов (≥3 пользователей, ≥2 заказов)
    print("\n[Шаг 2] Наполнение базы параметризованными запросами...")
    
    id_artur = driver.add_user("Артур", 28)
    id_alina = driver.add_user("Алина", 23)
    id_kristina = driver.add_user("Кристина", 31)
    id_ivan = driver.add_user("Иван", 20) # Специально без заказов для проверки LEFT JOIN
    
    if all([id_artur, id_alina, id_kristina, id_ivan]):
        print(f"Успешно созданы пользователи с ID: {id_artur}, {id_alina}, {id_kristina}, {id_ivan}")
        
        # Добавляем минимум 2 заказа на РАЗНЫХ пользователей
        driver.add_order(id_artur, 1250.00)
        driver.add_order(id_artur, 350.50)   # У Артура два заказа
        driver.add_order(id_alina, 450.00)   # У Алины один заказ
        driver.add_order(id_kristina, 2100.00) # У Кристины один заказ
        print("Тестовые заказы успешно добавлены в базу.")
    else:
        print("[Ошибка] Не удалось заполнить данные.")
        return

    # 3. Проверка агрегации и сортировки (LEFT JOIN + SUM + GROUP BY)
    print("\n[Шаг 3 & 4] Вывод агрегированных данных (Сортировка по убыванию):")
    report_before = driver.get_user_totals()
    print_report(report_before)

    # 4. Проверка критерия ON DELETE CASCADE
    print(f"\n[Шаг 5] Проверяем связь ON DELETE CASCADE.")
    print(f"Удаляем пользователя Артур (ID: {id_artur}). Его заказы должны исчезнуть автоматически.")
    
    driver.delete_user(id_artur)
    
    # Маленькая пауза для синхронизации с БД и выводим финальный отчет
    time.sleep(0.5)
    print("\nСостояние таблицы после удаления Артура:")
    report_after = driver.get_user_totals()
    print_report(report_after)
    
    print("\n=== [END] Лабораторная работа успешно продемонстрирована! ===")

if __name__ == "__main__":
    main()
