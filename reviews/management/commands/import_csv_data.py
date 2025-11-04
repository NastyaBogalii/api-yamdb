import csv
import os

from django.core.management.base import BaseCommand

from reviews.models import Category, Comment, Genre, Review, Title
from users.models import User


class Command(BaseCommand):
    help = 'Import data from CSV files to database'

    def handle(self, *args, **options):
        self.stdout.write('Starting data import...')
        try:
            self.import_users()
            self.import_categories()
            self.import_genres()
            self.import_titles()
            self.import_title_genre()
            self.import_reviews()
            self.import_comments()
            self.stdout.write(self.style.SUCCESS('Data imported successfully'))
        except FileNotFoundError as e:
            self.stdout.write(self.style.ERROR(f'File not found: {e}'))

    def _check_file_exists(self, filepath):
        if not os.path.exists(filepath):
            raise FileNotFoundError(filepath)

    def import_users(self):
        filepath = 'static/data/users.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                User.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'username': row['username'],
                        'email': row['email'],
                        'role': row.get('role', 'user'),
                        'bio': row.get('bio', ''),
                        'first_name': row.get('first_name', ''),
                        'last_name': row.get('last_name', ''),
                    }
                )
        self.stdout.write('Users imported')

    def import_categories(self):
        filepath = 'static/data/category.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Category.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'name': row['name'],
                        'slug': row['slug']
                    }
                )
        self.stdout.write('Categories imported')

    def import_genres(self):
        filepath = 'static/data/genre.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                Genre.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'name': row['name'],
                        'slug': row['slug']
                    }
                )
        self.stdout.write('Genres imported')

    def import_titles(self):
        filepath = 'static/data/titles.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                category_id = row['category']
                try:
                    category = Category.objects.get(id=category_id)
                except Category.DoesNotExist:
                    self.stdout.write(self.style.ERROR(
                        f'Category {category_id} not found'))
                    continue
                Title.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'name': row['name'],
                        'year': row['year'],
                        'description': row.get('description', ''),
                        'category': category
                    }
                )
        self.stdout.write('Titles imported')

    def import_title_genre(self):
        filepath = 'static/data/genre_title.csv'
        if not os.path.exists(filepath):
            self.stdout.write('Title-genre relations file not found, skipping')
            return
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    title = Title.objects.get(id=row['title_id'])
                    genre = Genre.objects.get(id=row['genre_id'])
                    title.genre.add(genre)
                except (Title.DoesNotExist, Genre.DoesNotExist) as e:
                    self.stdout.write(self.style.ERROR(f'Error: {e}'))
                    continue
        self.stdout.write('Title-genre relations imported')

    def import_reviews(self):
        filepath = 'static/data/review.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    title = Title.objects.get(id=row['title_id'])
                    author = User.objects.get(id=row['author'])
                except (Title.DoesNotExist, User.DoesNotExist) as e:
                    self.stdout.write(self.style.ERROR(f'Error: {e}'))
                    continue
                Review.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'title': title,
                        'author': author,
                        'text': row['text'],
                        'score': row['score'],
                        'pub_date': row['pub_date']
                    }
                )
        self.stdout.write('Reviews imported')

    def import_comments(self):
        filepath = 'static/data/comments.csv'
        self._check_file_exists(filepath)
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                try:
                    review = Review.objects.get(id=row['review_id'])
                    author = User.objects.get(id=row['author'])
                except (Review.DoesNotExist, User.DoesNotExist) as e:
                    self.stdout.write(self.style.ERROR(f'Error: {e}'))
                    continue
                Comment.objects.get_or_create(
                    id=row['id'],
                    defaults={
                        'review': review,
                        'author': author,
                        'text': row['text'],
                        'pub_date': row['pub_date']
                    }
                )
        self.stdout.write('Comments imported')
