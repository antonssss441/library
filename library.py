import requests
import os
import time
import json
import argparse
from urllib.parse import urlsplit, unquote, urljoin
from bs4 import BeautifulSoup
from pathlib import Path
from pathvalidate import sanitize_filename
from requests.exceptions import Timeout, HTTPError


def download_image(url, folder='images'):
    response = requests.get(url)
    response.raise_for_status()
    image_name = urlsplit(url).path.split("/")[-1]
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, image_name)
    with open (unquote(file_path), 'wb') as f:
        f.write(response.content)
    


def download_text(url, file_name, folder='books'):
    os.makedirs(folder, exist_ok=True)
    response = requests.get(url)
    response.raise_for_status()
    file_path = os.path.join(folder, f"{sanitize_filename(file_name)}.txt")
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(response.text)


def get_books_urls(start_page, end_page):
    books_urls = []
    for number in range(start_page, end_page):
        try: 
            url = f'https://knigofil.org/fighting-fantasy/page/{number}'
            response = requests.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'lxml')
            new_books = soup.find('div', class_='b-thumbnails')
            books = new_books.find_all('div', class_='book-thumbnail')
            for book in books:
                book_url = book.find('a')['href']
                books_urls.append(book_url)
        except TimeoutError as timeout_err:
            time.sleep(15)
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
    book = {'title': book_name, 'writer': book_writer, 'genre': book_genre, 'release':book_year}
    return book_name, book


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
    parser = argparse.ArgumentParser(description='Скрипт для получения ссылок книг со страниц сайта,получение информации о них, скачивание изображений и текстов книг')
    parser.add_argument('--start_page', type=int, help='Напишите номер начальной страницы для получения ссылок')
    parser.add_argument('--end_page', type=int, help='Напишите номер последней страницы для получения ссылок')
    parser.add_argument('--skip_imgs',action='store_true', help='Изображения книг не будут скачиваться')
    parser.add_argument('--skip_txt',action='store_true', help='тексты книг не будут скачиваться')
    args = parser.parse_args()
    books_urls = get_books_urls(args.start_page, args.end_page)
    all_books_info = []
    for book_url in books_urls:
        book_name, book = get_book_info(book_url)
        try: 
            book_text_url = get_book_text_url(book_url)
            book_image_url = get_book_image_url(book_url)
            book['book_path'] = f'books/{book_name}.txt'
            book['img_src'] = unquote(urlsplit(book_image_url).path.split("/")[-1])
            if book_text_url is None or book_image_url is None:
                print(f'Ссылка на текстовый файл (.txt) для книги {book_name} не найдена\n')
                continue
            all_books_info.append(book)
            print(f'Ссылка на скачивание: {book_text_url}')
            print(f'Ссылка на изображения: {book_image_url}\n')
            if not args.skip_txt:
                download_text(book_text_url, book_name)
            if not args.skip_imgs:
                download_image(book_image_url)
        except HTTPError as http_err:
            time.sleep(1)
    with open('books.json', 'a',encoding='utf-8') as file:
        json.dump(all_books_info, file, ensure_ascii=False, indent=4)
    
    
if __name__ == '__main__':
    main()

    