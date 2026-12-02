from django.conf import settings
from django.db import models


class Album(models.Model):

    class Genre(models.TextChoices):
        ROCK = 'ROCK', 'Rock'
        POP = 'POP', 'Pop'
        JAZZ = 'JAZZ', 'Jazz'
        HIPHOP = 'HIPHOP', 'Hip-Hop'
        ELECTRONIC = 'ELEC', 'Electronic'
        CLASSICAL = 'CLASS', 'Classical'
        METAL = 'METAL', 'Metal'
        OTHER = 'OTHER', 'Other'

    title = models.CharField(max_length=100)
    artist = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    genre = models.CharField(max_length=6, choices=Genre)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='albums',
        related_query_name='album',
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['title', 'artist']
        verbose_name = 'Album'
        verbose_name_plural = 'Albums'

    def __str__(self):
        return f'{self.title} ({self.artist})'

    def __repr__(self):
        return f'{self.title} / {self.artist} / {self.genre} ({self.get_genre_display()})'

class Comment(models.Model):

    text = models.TextField(max_length=500)
    timestamp = models.DateTimeField(auto_now_add=True)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='album_comments',
    )
    album = models.ForeignKey(
        Album,
        on_delete=models.CASCADE,
        related_name='comments',
    )

    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'

    def get_upvotes_count(self):
        return self.votes.filter(up_or_down=Vote.VoteType.UP).count()

    def get_downvotes_count(self):
        return self.votes.filter(up_or_down=Vote.VoteType.DOWN).count()

    def vote(self, user, up_or_down):
        possible_votes = {
            'up': Vote.VoteType.UP,
            'down': Vote.VoteType.DOWN,
        }
        users_vote = possible_votes.get(up_or_down)

        if users_vote is None:
            return

        Vote.objects.filter(user=user, comment=self).delete()
        Vote.objects.create(up_or_down=users_vote, user=user, comment=self)

    def get_comment_excerpt(self):
        if len(self.text) > 50:
            return self.text[:50] + '...'
        return self.text

    def __str__(self):
        return f'{self.get_comment_excerpt()} ({self.user.username})'

    def __repr__(self):
        return f'{self.get_comment_excerpt()} ({self.user.username} / {self.timestamp})'


class Vote(models.Model):

    class VoteType(models.TextChoices):
        UP = 'U', 'up'
        DOWN = 'D', 'down'

    up_or_down = models.CharField(max_length=1, choices=VoteType)
    timestamp = models.DateTimeField(auto_now_add=True)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='comment_votes',
    )
    comment = models.ForeignKey(
        Comment,
        on_delete=models.CASCADE,
        related_name='votes',
    )

    class Meta:
        verbose_name = 'Vote'
        verbose_name_plural = 'Votes'
        constraints = [
            models.UniqueConstraint(fields=['user', 'comment'], name='one_vote_per_user_and_comment'),
        ]

    def __str__(self):
        return f'{self.get_up_or_down_display()} on "{self.comment.get_comment_excerpt()}" by {self.user.username}'
