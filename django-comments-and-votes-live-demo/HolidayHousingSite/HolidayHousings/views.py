from django.shortcuts import render, redirect
from HolidayHousings.models import HolidayHousing, Comment
from HolidayHousings.forms import HolidayHousingForm, CommentForm

def housing_list(request):

    all_housings = HolidayHousing.objects.all()
    context = {'all_housings': all_housings}

    return render(request, 'housing-list.html', context)


def vote(request, pk: str, up_or_down: str):

    if not request.user.is_authenticated:
        return redirect('login')

    current_user = request.user

    holiday_housing = HolidayHousing.objects.get(id=pk)
    holiday_housing.vote(current_user, up_or_down)

    return redirect('housing-detail', pk=pk)


def housing_detail(request, **kwargs):
    housing_id = kwargs['pk']  # pk refers to "primary key"
    current_single_housing = HolidayHousing.objects.get(id=housing_id)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')

        comment_form = CommentForm(request.POST)

        if comment_form.is_valid():
            new_comment = comment_form.save(commit=False)
            new_comment.user = request.user
            new_comment.holiday_housing = current_single_housing
            new_comment.save()

            return redirect('housing-detail', pk=housing_id)
    else:
        comment_form = CommentForm()

    comments_on_the_housing = Comment.objects.filter(holiday_housing=current_single_housing)

    context = {
        'single_housing': current_single_housing,
        'upvotes': current_single_housing.get_upvotes_count(),
        'downvotes': current_single_housing.get_downvotes_count(),
        'comments_on_the_housing': comments_on_the_housing,
        'comment_form': comment_form,
    }

    return render(request, 'housing-detail.html', context)


def housing_create(request):

    if request.method == 'POST':

        form_in_function_based_view = HolidayHousingForm(request.POST)
        form_in_function_based_view.instance.user = request.user  # add also user to data

        if form_in_function_based_view.is_valid():
            new_housing = form_in_function_based_view.save(commit=False)
            new_housing.user = request.user
            new_housing.save()
            return redirect('housing-list')

        else:
            # print(form_in_function_based_view.errors)
            pass

        # print('REDIRECTING to housing list view.')
        return redirect('housing-list')

    else:  # request.method == 'GET'
        form_in_my_function_based_view = HolidayHousingForm()
        context = {'form': form_in_my_function_based_view}

        return render(request, 'housing-create.html', context)