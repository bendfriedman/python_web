from django import forms
from .models import Album, Comment


class AlbumForm(forms.ModelForm):

    class Meta:
        model = Album
        fields = ['title', 'artist', 'genre', 'description']


class CommentForm(forms.ModelForm):

    class Meta:
        model = Comment
        fields = ['text']
        labels = {'text': 'Your comment'}
        widgets = {'text': forms.Textarea(attrs={'rows': 3, 'cols': 50})}
