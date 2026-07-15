import json
from http.server import HTTPServer, SimpleHTTPRequestHandler
from jinja2 import Environment, FileSystemLoader, select_autoescape
from livereload import Server
from more_itertools import chunked
import os


def on_reload():
    os.makedirs('pages', exist_ok=True)
    with open('books.json', 'r', encoding='utf8') as file:
        books_json = file.read()

    books = json.loads(books_json)
    books_chunks = list(chunked(books, 10))
    total_pages=len(books_chunks)
    env = Environment(
        loader=FileSystemLoader('.'),
        autoescape=select_autoescape(['html', 'xml'])
    )
    template = env.get_template('template.html')
    for number, page in enumerate(books_chunks):
        current_page = number + 1
        rendered_page = template.render(
        books_chunks=page,
        current_page=current_page,
        total_pages=total_pages
        )

        with open(f'pages/index-{current_page}.html', 'w', encoding="utf8") as file:
            file.write(rendered_page)


on_reload()
server = Server()
server.watch('template.html', on_reload)
server.serve(root='.', default_filename='./pages/index-1.html')
