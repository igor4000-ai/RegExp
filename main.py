

import csv
import re

class Contact:
    """Инкапсулирует одну запись контактной книги."""
    def __init__(self, row):
        self.lastname = row[0]
        self.firstname = row[1]
        self.surname = row[2]
        self.organization = row[3]
        self.position = row[4]
        self.phone = row[5]
        self.email = row[6]
        self._normalize_name()
        self._normalize_phone()

    def _normalize_name(self):
        """Объединяет первые три поля и раскладывает обратно на lastname, firstname, surname."""
        full_name = ' '.join(part for part in [self.lastname, self.firstname, self.surname] if part)
        parts = full_name.split()
        if len(parts) == 1:
            self.lastname, self.firstname, self.surname = parts[0], '', ''
        elif len(parts) == 2:
            self.lastname, self.firstname, self.surname = parts[0], parts[1], ''
        else:
            self.lastname, self.firstname, self.surname = parts[0], parts[1], ' '.join(parts[2:])

    def _normalize_phone(self):
        """Приводит телефон к формату +7(999)999-99-99 доб.9999 (если есть добавочный)."""
        if not self.phone:
            return
        pattern = re.compile(
            r'(\+7|8)?\D*(\d{3})\D*(\d{3})\D*(\d{2})\D*(\d{2})'
            r'(?:\s*(?:доб\.?\s*|ext\.?\s*)(\d+))?',
            re.IGNORECASE
        )
        match = pattern.search(self.phone)
        if match:
            code = match.group(2)
            first = match.group(3)
            second = match.group(4)
            third = match.group(5)
            extension = match.group(6)
            formatted = f'+7({code}){first}-{second}-{third}'
            if extension:
                formatted += f' доб.{extension}'
            self.phone = formatted

    def as_list(self):
        """Возвращает запись в виде списка для записи в CSV."""
        return [self.lastname, self.firstname, self.surname,
                self.organization, self.position, self.phone, self.email]

    def key(self):
        """Ключ для сравнения – (фамилия, имя)."""
        return (self.lastname, self.firstname)

    def merge(self, other):
        """Объединяет другой контакт в текущий, перенося недостающие непустые поля."""
        for attr in ('surname', 'organization', 'position', 'phone', 'email'):
            if not getattr(self, attr) and getattr(other, attr):
                setattr(self, attr, getattr(other, attr))


class PhoneBookCleaner:
    """Управляет загрузкой, обработкой и сохранением телефонной книги."""
    def __init__(self, input_file):
        self.input_file = input_file
        self.headers = None
        self.contacts = []

    def load(self):
        """Загружает данные из CSV-файла."""
        with open(self.input_file, encoding='utf-8') as f:
            reader = csv.reader(f, delimiter=',')
            rows = list(reader)
        self.headers = rows[0]
        for row in rows[1:]:
            self.contacts.append(Contact(row))

    def drop_duplicates(self):
        """Оставляет только уникальные контакты по ключу (фамилия, имя), объединяя поля."""
        unique = {}
        for contact in self.contacts:
            key = contact.key()
            if key not in unique:
                unique[key] = contact
            else:
                unique[key].merge(contact)
        self.contacts = list(unique.values())

    def save(self, output_file='phonebook.csv'):
        """Сохраняет обработанную книгу в CSV."""
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, delimiter=',')
            writer.writerow(self.headers)
            for contact in self.contacts:
                writer.writerow(contact.as_list())

    def run(self):
        """Выполняет весь пайплайн: загрузка → удаление дублей → сохранение."""
        self.load()
        self.drop_duplicates()
        self.save()
        print("Готово! Результат сохранён в phonebook.csv")


if __name__ == '__main__':
    cleaner = PhoneBookCleaner('phonebook_raw.csv')
    cleaner.run()