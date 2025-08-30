from django.db import models
from django.conf import settings
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        CREATOR = 'CREATOR', 'Creator'
        TESTER = 'TESTER', 'Tester'
        USER = 'USER', 'User'

    role = models.CharField(max_length=50, choices=Role.choices, default=Role.USER)


class Studio(models.Model):
    name = models.CharField(max_length=100)
    logo = models.ImageField(upload_to='studio_logos/', blank=True, null=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='studio')

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Content(models.Model):
    class AgeRating(models.TextChoices):
        ALL = 'ALL', 'All'
        SEVEN = '7+', '+7'
        TWELVE = '12+', '+12'
        SIXTEEN = '16+', '+16'
        EIGHTEEN = '18+', '+18'

    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    title = models.CharField(max_length=200)
    description = models.TextField()
    cover_image = models.ImageField(upload_to='content_covers/')
    age_rating = models.CharField(max_length=10, choices=AgeRating.choices)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='%(class)s_contents')
    studio = models.ForeignKey(Studio, on_delete=models.CASCADE, related_name='%(class)s_contents')
    main_genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, related_name='%(class)s_main_content')
    secondary_genres = models.ManyToManyField(Genre, related_name='%(class)s_secondary_content', blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

    def __str__(self):
        return self.title


class Movie(Content):
    video_file = models.FileField(upload_to='movies/')


class Series(Content):
    pass


class Season(models.Model):
    title = models.CharField(max_length=100)
    series = models.ForeignKey(Series, on_delete=models.CASCADE, related_name='seasons')
    season_number = models.PositiveSmallIntegerField()

    class Meta:
        unique_together = ('series', 'season_number')

    def __str__(self):
        return f'{self.series.title} - Season {self.season_number}'


class Episode(models.Model):
    title = models.CharField(max_length=100)
    season = models.ForeignKey(Season, on_delete=models.CASCADE, related_name='episodes')
    episode_number = models.PositiveSmallIntegerField()
    video_file = models.FileField(upload_to='episodes/')

    class Meta:
        unique_together = ('season', 'episode_number')

    def __str__(self):
        return f'{self.season} - E{self.episode_number} {self.title}'
