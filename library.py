import requests
import os
from urllib.parse import urlsplit, unquote, urljoin
from bs4 import BeautifulSoup
from pathlib import Path
from pathvalidate import sanitize_filename


def download_image(url, folder='images'):
    response = requests.get(url)
    response.raise_for_status()
    image_name = urlsplit(url).path.split("/")[-1]
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, image_name)
    with open (unquote(file_path), 'wb') as f:
        f.write(response.content)


def download_text(url,file_name, folder='books'):
    os.makedirs(folder, exist_ok=True)
    response = requests.get(url)
    response.raise_for_status()
    file_path = os.path.join(folder, f"{sanitize_filename(file_name)}.txt")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(response.text)


def get_books_urls():
    url = 'https://knigofil.org/'
    response = requests.get(url)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, 'lxml')
    new_books = soup.find('div', class_='b-thumbnails')
    books = new_books.find_all('div', class_='book-thumbnail')
    books_urls = []
    for book in books:
        book_url = book.find('a')['href']
        books_urls.append(book_url)
    return books_urls


def get_book_info(book_url):
    book_response = requests.get(book_url)
    book_response.raise_for_status()
    soup = BeautifulSoup(book_response.text, 'lxml')
    book_name = soup.find('h1').text
    book_info = soup.find_all('div', class_='big-book-stat')
    all_info_book = []
    for info in book_info:
        if info.find('a') is None:
            continue
        book_info = info.find('a').text
        all_info_book.append(book_info)
    book_writer = all_info_book[0]
    book_genre = all_info_book[1]
    book_year = all_info_book[2]
    print(F'Название книги: {book_name}')
    print(f'Имя автора: {book_writer}')
    print(f'Жанр: {book_genre}')
    print(f'Год издания: {book_year}\n')
    return book_name


def get_book_text_url(book_url):
    book_response = requests.get(book_url)
    book_response.raise_for_status()
    soup = BeautifulSoup(book_response.text, 'lxml')
    book_texts_urls = soup.find_all('div', class_='download-link')
    for link in book_texts_urls:
        download_link = link.find('a')['href']
        extention = Path(download_link).suffix
        if extention == '.txt':    
            book_text_url = urljoin('https://knigofil.org', download_link)
            return book_text_url


def get_book_image_url(book_url):
    book_response = requests.get(book_url)
    book_response.raise_for_status()
    soup = BeautifulSoup(book_response.text, 'lxml')
    book_image_url = urljoin('https://knigofil.org', soup.find('div', class_= 'big-book-left-block').find('img')['src'])
    return book_image_url


def main():
    books_urls = get_books_urls()
    for book_url in books_urls:
        book_name = get_book_info(book_url)
        book_text_url = get_book_text_url(book_url)
        book_image_url = get_book_image_url(book_url)
        download_text(book_text_url, book_name)
        download_image(book_image_url)
    
    
if __name__ == '__main__':
    main()

    