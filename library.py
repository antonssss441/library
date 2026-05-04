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


def main():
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
    for book_url in books_urls:
        book_response = requests.get(book_url)
        book_response.raise_for_status()
        soup = BeautifulSoup(book_response.text, 'lxml')
        book_image_url = urljoin('https://knigofil.org', soup.find('div', class_= 'big-book-left-block').find('img')['src'])
        download_image(book_image_url)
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
        print(book_writer)
        print(book_genre)
        print(book_year)
        book_texts_urls = soup.find_all('div', class_='download-link')
        for book_text_url in book_texts_urls:
            book_text_url = book_text_url.find('a')['href']
            extention = Path(book_text_url).suffix
            if extention == '.txt':
                book_text_url = urljoin('https://knigofil.org', book_text_url)
                print(book_text_url)
                break
        download_text(book_text_url, book_name)


if __name__ == '__main__':
    main()

    