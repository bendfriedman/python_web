from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required

from .models import Album, Comment
from .forms import AlbumForm, CommentForm


def album_list(request):
    all_albums = Album.objects.all()
    context = {'album_list': all_albums}
    return render(request, 'album-list.html', context)


def album_detail(request, pk):
    single_album = Album.objects.get(id=pk)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        comment_form = CommentForm(request.POST)

        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.user = request.user
            new_comment.album = single_album
            new_comment.save()
            return redirect('album-detail', pk=pk)

    else:
        comment_form = CommentForm()

    context = {
        'single_album': single_album,
        'comments': single_album.comments.all(),
        'comment_form': comment_form,
    }
    return render(request, 'album-detail.html', context)


@login_required
def comment_vote(request, pk, comment_pk, up_or_down):
    comment = Comment.objects.get(id=comment_pk, album_id=pk)
    comment.vote(request.user, up_or_down)
    return redirect('album-detail', pk=pk)


@login_required
def album_create(request):

    if request.method == 'POST':
        form = AlbumForm(request.POST)

        if form.is_valid():
            new_album = form.save(commit=False)
            new_album.user = request.user
            new_album.save()
            return redirect('album-detail', pk=new_album.pk)

    else:
        form = AlbumForm()

    return render(request, 'album-create.html', {'form': form})


@login_required
def album_delete(request, pk):
    single_album = Album.objects.get(id=pk)

    if request.method == 'POST':
        Album.objects.filter(id=pk).delete()
        return redirect('album-list')

    return render(request, 'album-delete.html', {'single_album': single_album})
