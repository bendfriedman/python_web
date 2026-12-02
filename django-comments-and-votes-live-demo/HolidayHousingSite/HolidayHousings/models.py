from django.db import models
from django.conf import settings


class HolidayHousing(models.Model):

    class HousingType(models.TextChoices):
        FLAT = 'F', 'flat'
        HOUSE = 'H', 'house'
        SPECIALLOCATION = 'S', 'special location'

    type = models.CharField(
        max_length=1,
        choices=HousingType
    )

    class CostType(models.TextChoices):
        CHEAP = 'C', 'cheap'
        AFFORDABLE = 'A', 'affordable'
        EXPENSIVE = 'E', 'expensive'
        LUXURY = 'L', 'luxury'

    costs = models.CharField(
        max_length=1,
        choices=CostType
    )

    class LocationType(models.TextChoices):
        METROPOLIS = 'M', 'metropolis'
        VILLAGE = 'V', 'village'
        NATURE = 'N', 'nature'

    location = models.CharField(
        max_length=1,
        choices=LocationType
    )

    title = models.CharField(max_length=50)

    rooms = models.IntegerField()

    specials = models.CharField(max_length=50)

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='holiday_housings',  # -> user.holiday_housings.all()
        related_query_name='holiday_housing',  # -> User.objects.filter(holiday_housing__location='N')
    )

    class Meta:
        ordering = ['costs', 'type', 'location']
        verbose_name = 'Holiday Housing'
        verbose_name_plural = 'Holiday Housings'

    def get_upvotes(self):
        upvotes = Vote.objects.filter(up_or_down='U', holiday_housing=self)
        return upvotes

    def get_upvotes_count(self):
        return self.get_upvotes().count()

    def get_downvotes(self):
        downvotes = Vote.objects.filter(up_or_down='D', holiday_housing=self)
        return downvotes

    def get_downvotes_count(self):
        return self.get_downvotes().count()

    def vote(self, user, up_or_down):

        possible_votes = {
            'up': 'U',
            'down': 'D'
        }

        users_vote = possible_votes.get(up_or_down)

        if users_vote is not None:
            vote = Vote.objects.create(
                up_or_down=users_vote,
                user=user,
                holiday_housing=self
            )

            # Vote.objects.create(
            #     user=user,
            #     holiday_housing=self,
            #     defaults={'up_or_down': users_vote},
            # )

            print('DEBUGGING HolidayHousing Vote:', vote)
        else:
            print('Invalid Vote value!! : ', up_or_down)


    def __str__(self):

        def get_str_for_rooms():

            if self.rooms > 1:
                return 'rooms'

            return 'room'

        return f'{self.title} - {self.get_costs_display()} {self.rooms} {get_str_for_rooms()} {self.get_type_display()} in {self.get_location_display()}'

    def __repr__(self):
        return f'{self.title} / Location: {self.get_location_display()} / Costs: {self.get_costs_display()} / Type: {self.get_type_display()} / Rooms: {self.rooms} / Specials: {self.specials}'


class Comment(models.Model):

    text = models.TextField(max_length=500)
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    holiday_housing = models.ForeignKey(HolidayHousing, on_delete=models.CASCADE)

    class Meta:
        ordering = ['timestamp']
        verbose_name = 'Comment'
        verbose_name_plural = 'Comments'

    def get_comment_excerpt(self):
        if len(self.text) > 50:
            return self.text[:50] + '...'
        else:
            return self.text

    def __str__(self):
        return f'{self.get_comment_excerpt()} ({self.user.username})'

    def __repr__(self):
        return f'{self.get_comment_excerpt()} ({self.user.username} / {str(self.timestamp)})'


class Vote(models.Model):

    class VoteType(models.TextChoices):
        UP = 'U', 'up'
        DOWN = 'D', 'down'

    up_or_down = models.CharField(max_length=1, choices=VoteType)

    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    holiday_housing = models.ForeignKey(HolidayHousing, on_delete=models.CASCADE)

    def __str__(self):
        return f'{self.up_or_down} on {self.holiday_housing} by {self.user.username}'

    def __repr__(self):
        return f'{self.up_or_down} on {self.holiday_housing} by {self.user.username} ({self.timestamp})'
