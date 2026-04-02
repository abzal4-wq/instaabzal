from django.shortcuts import render, redirect, get_object_or_404
from .models import Story, StoryReply
from django.contrib.auth.decorators import login_required
from .forms import StoryForm
from django.utils import timezone
from datetime import timedelta
from stories.models import Story
from app.models import Post
from django.db.models import Max



def home_view(request):
    posts = Post.objects.all().order_by('-created_at')

    # 🔥 storylar (24 soatlik)
    last_24_hours = timezone.now() - timedelta(hours=24)
    

    latest = Story.objects.values('user').annotate(
    latest_time=Max('created_at')
)

    stories = Story.objects.filter(
    created_at__in=[x['latest_time'] for x in latest]
    ).select_related('user').order_by('-created_at')

    return render(request, 'home.html', {
        'posts': posts,
        'stories': stories
    })

def story_view(request, story_id):
    story = get_object_or_404(Story, id=story_id)

    return render(request, 'stories/story_view.html', {
        'story': story
    })

@login_required
def add_story(request):
    if request.method == "POST":
        form = StoryForm(request.POST, request.FILES)
        if form.is_valid():
            story = form.save(commit=False)
            story.user = request.user
            story.save()
            return redirect('home')
    else:
        form = StoryForm()

    return render(request, 'stories/add_story.html', {'form': form})



def story_list(request):
    last_24_hours = timezone.now() - timedelta(hours=24)

    stories = Story.objects.filter(
        created_at__gte=last_24_hours
    ).select_related('user').order_by('-created_at')

    return render(request, 'stories/story_list.html', {
        'stories': stories
    })


@login_required
def story_view(request, id):
    story = get_object_or_404(Story, id=id)

    if request.method == 'POST':
        text = request.POST.get('text')
        if text:
            StoryReply.objects.create(
                story=story,
                sender=request.user,
                text=text
            )
            return redirect('story_view', id=story.id)

    return render(request, 'stories/story_view.html', {'story': story})