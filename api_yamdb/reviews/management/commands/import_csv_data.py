import csv
import os
from datetime import datetime

from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

from reviews.models import Category, Comment, Genre, Review, Title

User = get_user_model()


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
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Error: {e}'))

    def import_users(self):
        filepath = 'static/data/users.csv'
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                user = User(
                    id=row['id'],
                    username=row['username'],
                    email=row['email'],
                    role=row.get('role', 'user'),
                    bio=row.get('bio', ''),
                    first_name=row.get('first_name', ''),
                    last_name=row.get('last_name', ''),
                )
                user.save()
        self.stdout.write('Users imported')

    def import_categories(self):
        filepath = 'static/data/category.csv'
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                category = Category(
                    id=row['id'],
                    name=row['name'],
                    slug=row['slug']
                )
                category.save()
        self.stdout.write('Categories imported')

    def import_genres(self):
        filepath = 'static/data/genre.csv'
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                genre = Genre(
                    id=row['id'],
                    name=row['name'],
                    slug=row['slug']
                )
                genre.save()
        self.stdout.write('Genres imported')

    def import_titles(self):
        filepath = 'static/data/titles.csv'
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                title = Title(
                    id=row['id'],
                    name=row['name'],
                    year=row['year'],
                    description=row.get('description', ''),
                    category=Category.objects.get(id=row['category'])
                )
                title.save()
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
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                pub_date_str = row['pub_date']
                try:
                    pub_date = datetime.strptime(
                        pub_date_str, '%Y-%m-%dT%H:%M:%S.%fZ'
                    )
                except ValueError:
                    pub_date = datetime.now()
                
                review = Review(
                    id=row['id'],
                    title=Title.objects.get(id=row['title_id']),
                    text=row['text'],
                    author=User.objects.get(id=row['author']),
                    score=row['score'],
                    pub_date=pub_date
                )
                review.save()
        self.stdout.write('Reviews imported')

    def import_comments(self):
        filepath = 'static/data/comments.csv'
        with open(filepath, encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                comment = Comment(
                    id=row['id'],
                    review=Review.objects.get(id=row['review_id']),
                    text=row['text'],
                    author=User.objects.get(id=row['author']),
                    pub_date=row['pub_date']
                )
                comment.save()
        self.stdout.write('Comments imported')
