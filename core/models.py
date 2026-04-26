from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_admin = models.BooleanField(default=False)
    is_stylist = models.BooleanField(default=False)
class Dress(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    name = models.CharField(max_length=100)

    category = models.CharField(
    max_length=20,
    choices=[
        ("casual","Casual"),
        ("traditional","Traditional"),
        ("party","Party")
    ]
)

    gender = models.CharField(
        max_length=10,
        choices=[
            ("male","Male"),
            ("female","Female")
        ]
    )

    size = models.CharField(
        max_length=5,
        choices=[
            ("S","S"),
            ("M","M"),
            ("L","L"),
            ("XL","XL")
        ],
        default="M"
    )

    image = models.ImageField(upload_to="dresses/")
    color = models.CharField(max_length=30, default="dark")
class Recommendation(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    dress = models.ForeignKey(Dress, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
class StylistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    experience = models.CharField(max_length=100)
class Tag(models.Model):
    name = models.CharField(max_length=50)  # casual, party, trendy

class DressTag(models.Model):
    dress = models.ForeignKey(Dress, on_delete=models.CASCADE)
    tag = models.ForeignKey(Tag, on_delete=models.CASCADE)
    def __str__(self):
        return self.name


    def __str__(self):
        return f"{self.user.username} - {self.dress.name}"